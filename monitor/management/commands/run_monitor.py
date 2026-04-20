import time

from django.core.management.base import BaseCommand

from monitor.services import get_due_sites, perform_check


class Command(BaseCommand):
    help = "Aktiw sahypalary interval boýunça awtomatiki barlaýar."

    def add_arguments(self, parser):
        parser.add_argument(
            "--sleep",
            type=int,
            default=5,
            help="Her siklden soň näçe sekunt garaşmaly.",
        )

    def handle(self, *args, **options):
        sleep_seconds = options["sleep"]
        self.stdout.write(self.style.SUCCESS("Monitoring hyzmaty başlady."))

        while True:
            due_sites = get_due_sites()
            for site in due_sites:
                perform_check(site)
                self.stdout.write(f"{site.name} barlanyldy.")
            time.sleep(sleep_seconds)
