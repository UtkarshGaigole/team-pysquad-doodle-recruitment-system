from utils.database import *

init_database()

insert_candidate(
    "torvalds",
    8,
    "HIRE",
    0.98,
)

print(get_all_candidates())