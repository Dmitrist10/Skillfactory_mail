from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib.auth.models import User
from .models import Category_Subscription, Article
from django.contrib.sites.models import Site

def notify_Users_AboutNewArticleInCategory(sender, instance, created, **kwargs):
    if created:
        subscribers = Category_Subscription.objects.filter(category=instance.category)
        site = Site.objects.get_current()

        for s in subscribers:
            html_content = render_to_string(
                'newsportal/mails/newArticleInCategoryMail.html',
                {
                    'article': instance,
                    'user': s.user,
                    'site': site,
                }
            )

            msg = EmailMultiAlternatives(
                subject=f"A new Article in category {instance.category.name} just came out!",
                body=f"Articles Title '{instance.title}'",
                from_email='Stumpfa84@gmail.com',
                to=[s.user.email]
            )
            msg.attach_alternative(html_content, "text/html")
            msg.send()

# Connect to check if a new Article came out
post_save.connect(notify_Users_AboutNewArticleInCategory, sender=Article)

def send_welcome_email(sender, instance, created, **kwargs):
    if created:
        site = Site.objects.get_current()
        html_content = render_to_string(
            'newsportal/mails/welcome_email.html',
            {
                'user': instance,
                'site': site,
            }
        )
        
        text_content = render_to_string(
            'newsportal/mails/welcome_email.txt',
            {
                'user': instance,
            }
        )

        msg = EmailMultiAlternatives(
            subject="Welcome to our News Portal!",
            body=text_content,
            from_email='Stumpfa84@gmail.com',
            to=[instance.email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()

post_save.connect(send_welcome_email, sender=User)