from eralchemy2 import render_er
from os import getenv, makedirs
from ..config import metadata
from ..tables import (
    answers_table,
    answer_match_pairs_table,
    questions_table,
    question_settings_table,
    sessions_table,
    session_results_table,
    user_choices_table,
    user_inputs_table,
    user_orders_table,
    user_matches_table,
    tests_table,
    test_settings_table,
    topics_table,
    topic_test_table,
    users_table,
)

#  устанавливаем graphwiz здесь - https://graphviz.org/download/, в exe файле ставим чекбокс - Add to PATH
#  pip install eralchemy2[graphwiz]

filename = getenv("DOT_FILENAME", "d")
render_er(metadata, f"./orm/models_view/{filename}.dot")
print(f"Сохранено в ./models_view/{filename}.dot")

#  python models_viewer.py
# dot -Tpng -Gdpi=300 -Grankdir=LR -Gfontsize=10 -Gnodesep=0.8 -Granksep=1.2 XXX.dot -o XXX.png
# dot -Tpng -Gdpi=300 -Grankdir=LR -Gfontsize=10 -Gnodesep=0.8 -Granksep=1.2 diagram.dot -o diagram.png
