# scripts/demo_db.py
from utils.database import init_db, create_user, create_book, create_summary, get_summaries_by_user, verify_user_credentials
init_db()

# Create user
uid = create_user("Ruthvika", "ruthvika@example.com", "StrongPass123")
print("User ID:", uid)

# Verify credentials
user = verify_user_credentials("ruthvika@example.com", "StrongPass123")
print("Verified user:", user)

# Create book
bid = create_book(uid, "Example Book", author="Some Author", chapter="Ch 1", file_path="data/uploads/book1.pdf", raw_text="Full text here...")
print("Book ID:", bid)

# Update status to processing then completed
from utils.database import update_book_status
update_book_status(bid, "processing")
update_book_status(bid, "completed")

# Create a summary
sid = create_summary(bid, uid, "This book is about...", summary_length="short", summary_style="paragraphs", chunk_summaries=[{"chunk":1,"summary":"A"}], processing_time=2.3)
print("Summary ID:", sid)

# Retrieve summaries by user
summaries = get_summaries_by_user(uid)
print("Summaries:", summaries)
