import logging
from django.conf import settings
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from django.core.management.base import BaseCommand
from django_apscheduler.jobstores import DjangoJobStore
from django_apscheduler.models import DjangoJobExecution
from datetime import timedelta
from django.utils import timezone
from newsportal.models import Article, Category, Category_Subscription
from django.contrib.auth.models import User
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib.sites.models import Site

logger = logging.getLogger(__name__)

def send_weekly_newsletter():
    last_week = timezone.now() - timedelta(days=7)
    users = User.objects.all()

    for user in users:
        subscriptions = Category_Subscription.objects.filter(user=user)
        subscribed_categories = [s.category for s in subscriptions]
        
        articles = Article.objects.filter(
            creation_date__gte=last_week,
            category__in=subscribed_categories
        ).distinct()

        if articles:
            html_content = render_to_string(
                'newsportal/mails/weekly_newsletter.html',
                {
                    'user': user,
                    'articles': articles,
                    'site': Site.objects.get_current(),
                }
            )
            
            text_content = render_to_string(
                'newsportal/mails/weekly_newsletter.txt',
                {
                    'user': user,
                    'articles': articles,
                    'site': Site.objects.get_current(),
                }
            )

            msg = EmailMultiAlternatives(
                subject="Your weekly newsletter is here!",
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[user.email]
            )
            msg.attach_alternative(html_content, "text/html")
            msg.send()

def delete_old_job_executions(max_age=604_800):
    DjangoJobExecution.objects.delete_old_job_executions(max_age)  # type: ignore

class Command(BaseCommand):
    help = "Runs apscheduler."

    def handle(self, *args, **options):
        scheduler = BlockingScheduler(timezone=settings.TIME_ZONE)
        scheduler.add_jobstore(DjangoJobStore(), "default")

        scheduler.add_job(
            send_weekly_newsletter,
            # trigger=CronTrigger(minute="*"),
            trigger=CronTrigger(day_of_week="mon", hour="10", minute="00"),
            id="send_weekly_newsletter",
            max_instances=1,
            replace_existing=True,
        )
        logger.info("Added weekly job: 'send_weekly_newsletter'.")

        scheduler.add_job(
            delete_old_job_executions,
            trigger=CronTrigger(
                day_of_week="mon", hour="00", minute="00"
            ),
            id="delete_old_job_executions",
            max_instances=1,
            replace_existing=True,
        )
        logger.info(
            "Added weekly job: 'delete_old_job_executions'."
        )

        try:
            logger.info("Starting scheduler...")
            scheduler.start()
        except KeyboardInterrupt:
            logger.info("Stopping scheduler...")
            scheduler.shutdown()
            logger.info("Scheduler shut down successfully!")