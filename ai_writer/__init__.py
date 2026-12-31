"""AI X-post drafting for fresh Sunrisers stories.

Pipeline: fresh story -> safe article reader -> Gemini reads the whole story
and picks the strongest SRH-relevant angle -> validation/repair -> text-only
draft stored in post_drafts for human review. Nothing is posted to X.
"""
