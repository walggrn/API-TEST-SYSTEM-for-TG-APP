from sqlalchemy import (
    Table,
    Column,
    Integer,
    String,
    Boolean,
    Float,
    ForeignKey,
    Enum,
    ARRAY,
    Index,
    text,
)
from orm.config import metadata
from enums.users import UserRole
from enums.questions import QuestionType
from enums.answers import AnswerContentType, AnswerMatchSide
from enums.sessions import SessionState, SessionResult

users_table = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("tg_id", Integer, unique=True, index=True, nullable=False),
    Column("tg_username", String(32), nullable=True, server_default=None),
    Column("tg_first_name", String(64), nullable=False),
    Column("tg_last_name", String(64), nullable=True, server_default=None),
    Column(
        "role",
        Enum(UserRole, name="user_role"),
        nullable=False,
        server_default=UserRole.COMMON_USER.value,
    ),
    Column("created_at", Integer, nullable=False),
    Column("is_blocked", Boolean, nullable=False, server_default=None),
)


topics_table = Table(
    "topics",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String(32), unique=True, nullable=False),
)


tests_table = Table(
    "tests",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("key_name", String(16), unique=True, nullable=False, index=True),
    Column(
        "created_by",
        Integer,
        ForeignKey("users.id"),
        nullable=False,
    ),
    Column("created_at", Integer, nullable=False),
    Column("published_at", Integer, nullable=True, default=None),
    Column("hide_at", Integer, nullable=True, default=None),
    Column("title", String(32), nullable=False),
    Column("description", String(256), nullable=True, default=None),
)


topic_test_table = Table(
    "topic_test",
    metadata,
    Column(
        "test_id",
        Integer,
        ForeignKey("tests.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "topic_id",
        Integer,
        ForeignKey("topics.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    ),
)


test_settings_table = Table(
    "test_settings",
    metadata,
    Column(
        "test_key_name",
        String,
        ForeignKey("tests.key_name", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("is_private", Boolean, nullable=False, server_default="false"),
    Column("private_key", String(60), nullable=True, server_default=None),
    Column("test_pass_time", Integer, nullable=True, server_default=None),
    Column("can_view_received_points", Boolean, nullable=False, server_default="false"),
    Column("pass_percent", Float, nullable=True, server_default=None),
    Column("limit_attempts", Integer, nullable=True, server_default=None),
    Column("fixed_question_positions", Boolean, nullable=False, server_default="false"),
)


questions_table = Table(
    "questions",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column(
        "test_key_name",
        String,
        ForeignKey("tests.key_name", ondelete="CASCADE"),
        index=True,
        nullable=False,
    ),
    Column(
        "type",
        Enum(QuestionType, name="question_type"),
        nullable=False,
    ),
    Column("order_in_test", Integer, nullable=False),
    Column("text", String(256), nullable=False),
)


question_settings_table = Table(
    "question_settings",
    metadata,
    Column(
        "question_id",
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("point", Float, nullable=False, server_default="1.0"),
    Column("penalty", Float, nullable=False),
    Column("partial_credit", Boolean, nullable=False, server_default="false"),
)


answers_table = Table(
    "answers",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column(
        "question_id",
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    ),
    Column(
        "content_type",
        Enum(AnswerContentType, name="answer_content_type"),
        nullable=False,
        server_default=AnswerContentType.TEXT.value,
    ),
    Column(
        "side",
        Enum(AnswerMatchSide, name="answer_match_side"),
        nullable=True,
        server_default=None,
    ),
    Column("content", String(1024), nullable=False),
    Column("display_order", Integer, nullable=True, server_default=None),
    Column("correct_order", Integer, nullable=True, server_default=None),
    Column("is_correct", Boolean, nullable=True, server_default=None),
    Index(
        "ix_question_answers_display_order", "question_id", "display_order", unique=True
    ),
    Index(
        "ix_question_answers_correct_order",
        "question_id",
        "correct_order",
        unique=True,
        postgresql_where=text("correct_order IS NOT NULL"),
    ),
)


answer_match_pairs_table = Table(
    "answer_match_pairs",
    metadata,
    Column(
        "question_id",
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "left_answer_id",
        Integer,
        ForeignKey("answers.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "right_answer_id",
        Integer,
        ForeignKey("answers.id", ondelete="CASCADE"),
        nullable=False,
    ),
)


sessions_table = Table(
    "sessions",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column(
        "user_tg_id",
        Integer,
        ForeignKey("users.tg_id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    ),
    Column(
        "test_key_name",
        String,
        ForeignKey("tests.key_name", ondelete="CASCADE"),
        index=True,
        nullable=False,
    ),
    Column("question_ids", ARRAY(Integer, dimensions=1), nullable=False),
    Column("current_position", Integer, nullable=False, server_default="0"),
    Column(
        "state",
        Enum(SessionState, name="test_session_state"),
        nullable=False,
        server_default=SessionState.IN_PROGRESS.value,
    ),
    Column("started_at", Integer, nullable=False),
    Column("expires_at", Integer, nullable=True, server_default=None),
    Column("finished_at", Integer, nullable=True, server_default=None),
    Column("progress_percent", Float, nullable=True, server_default=None),
)

session_results_table = Table(
    "session_results",
    metadata,
    Column(
        "session_id",
        Integer,
        ForeignKey("sessions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "result",
        Enum(SessionResult, name="session_result"),
        nullable=True,
        server_default=None,
    ),
    Column("total_points", Float, nullable=True, server_default=None),
    Column("max_points", Float, nullable=True, server_default=None),
)

user_choices_table = Table(
    "user_choices",
    metadata,
    Column(
        "session_id",
        Integer,
        ForeignKey("sessions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "question_id",
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "answer_id",
        Integer,
        ForeignKey("answers.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


user_inputs_table = Table(
    "user_inputs",
    metadata,
    Column(
        "session_id",
        Integer,
        ForeignKey("sessions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "question_id",
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("input_text", String(64), nullable=False),
)


user_orders_table = Table(
    "user_orders",
    metadata,
    Column(
        "session_id",
        Integer,
        ForeignKey("sessions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "question_id",
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("order_answer_ids", ARRAY(Integer, dimensions=1), nullable=False),
)


user_matches_table = Table(
    "user_matches",
    metadata,
    Column(
        "session_id",
        Integer,
        ForeignKey("sessions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "question_id",
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "left_answer_id",
        Integer,
        ForeignKey("answers.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "right_answer_id",
        Integer,
        ForeignKey("answers.id", ondelete="CASCADE"),
        nullable=False,
    ),
)
