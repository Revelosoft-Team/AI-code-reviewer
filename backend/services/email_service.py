
import smtplib
from email.message import EmailMessage

from config.settings import settings


class EmailService:

    def send_review_email(
        self,
        recipient_email,
        pr_title,
        repository,
        pr_number,
        review_summary,
        comment_url,
    ):
        message = EmailMessage()

        message["Subject"] = f"AI Code Review Completed: PR #{pr_number}"
        message["From"] = settings.smtp_from_email
        message["To"] = recipient_email

        message.set_content(
            f"""
Hello,

Your AI Code Review has been completed!

Repository: {repository}
Pull Request: #{pr_number}
Title: {pr_title}

Review Summary:
{review_summary}

View the review:
{comment_url}

Regards,
AI Code Reviewer Agent
"""
        )

        try:
            with smtplib.SMTP(
                settings.smtp_host,
                settings.smtp_port
            ) as server:

                server.starttls()

                server.login(
                    settings.smtp_username,
                    settings.smtp_password
                )

                server.send_message(message)

            print("[EMAIL] Review notification sent successfully!")

        except Exception as error:
            print("[EMAIL] Failed to send notification:", repr(error))
