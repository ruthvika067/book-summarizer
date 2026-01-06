from utils.database import (
    get_summaries_by_user,
    get_summaries_by_book,
    delete_summary
)

def fetch_user_summaries(user_id):
    return get_summaries_by_user(user_id)


def fetch_book_versions(book_id):
    return get_summaries_by_book(book_id)


def remove_summary(summary_id, user_id):
    delete_summary(summary_id, user_id)
