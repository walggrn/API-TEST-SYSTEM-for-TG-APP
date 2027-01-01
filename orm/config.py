from sqlalchemy import MetaData
from sqlalchemy.orm import registry, relationship

metadata = MetaData()
mapper_registry = registry()

_configured = False

from sqlalchemy.orm import registry

mapper_registry = registry()
_configured = False


def configure_mappers() -> None:
    global _configured
    if _configured:
        return
    _configured = True

    from domain.answers import BaseAnswerDomain
    from domain.match_pairs import MatchPairDomain
    from domain.question_settings import QuestionSettingDomain
    from domain.questions import BaseQuestionDomain
    from domain.session_answers import (
        UserChoiceAnswerDomain,
        UserInputAnswerDomain,
        UserOrderAnswerDomain,
        UserMatchAnswerDomain,
    )
    from domain.sessions import SessionDomain
    from domain.test_settings import TestSettingDomain
    from domain.tests import TestDomain
    from domain.topics import TopicDomain
    from domain.users import UserDomain

    from orm.tables import (
        answers_table,
        answer_match_pairs_table,
        question_settings_table,
        questions_table,
        user_choices_table,
        user_inputs_table,
        user_orders_table,
        user_matches_table,
        sessions_table,
        test_settings_table,
        tests_table,
        topics_table,
        topic_test_table,
        users_table,
    )

    mapper_registry.map_imperatively(UserDomain, users_table)
    mapper_registry.map_imperatively(
        TopicDomain,
        topics_table,
        properties={
            "tests": relationship(
                TestDomain,
                secondary=topic_test_table,
                back_populates="topics",
                collection_class=tuple,
            )
        },
    )
    mapper_registry.map_imperatively(
        TestDomain,
        tests_table,
        properties={
            "topics": relationship(
                TopicDomain,
                secondary=topic_test_table,
                back_populates="tests",
                collection_class=tuple,
            )
        },
    )
    mapper_registry.map_imperatively(TestSettingDomain, test_settings_table)
    mapper_registry.map_imperatively(SessionDomain, sessions_table)
    mapper_registry.map_imperatively(BaseQuestionDomain, questions_table)
    mapper_registry.map_imperatively(QuestionSettingDomain, question_settings_table)
    mapper_registry.map_imperatively(BaseAnswerDomain, answers_table)
    mapper_registry.map_imperatively(MatchPairDomain, answer_match_pairs_table)
    mapper_registry.map_imperatively(UserChoiceAnswerDomain, user_choices_table)
    mapper_registry.map_imperatively(UserInputAnswerDomain, user_inputs_table)
    mapper_registry.map_imperatively(UserOrderAnswerDomain, user_orders_table)
    mapper_registry.map_imperatively(UserMatchAnswerDomain, user_matches_table)
