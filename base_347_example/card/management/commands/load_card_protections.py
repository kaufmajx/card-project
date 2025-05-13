# management/commands/load_card_protections.py

from django.core.management.base import BaseCommand
from card.models import Card, Protection

class Command(BaseCommand):
    help = 'Load protection data for specific credit cards'

    def handle(self, *args, **options):
        protections = {
            "Chase Sapphire Reserve": [
                {
                    "category": "Travel Insurance",
                    "name": "Trip Cancellation/Interruption",
                    "coverage": "Up to $10,000 per person",
                },
                {
                    "category": "Trip Delay",
                    "name": "Trip Delay Reimbursement",
                    "coverage": "Up to $500 per ticket",
                    "min_delay": "6 hours",
                },
                {
                    "category": "Streaming & Cell Protection",
                    "name": "Cell Phone Protection",
                    "coverage": "$800 per claim",
                    "notes": "Must pay with the card, $50 deductible",
                },
            ],
            "American Express Platinum": [
                {
                    "category": "Travel Insurance",
                    "name": "Trip Cancellation/Interruption",
                    "coverage": "Up to $10,000 per trip, $20,000 per year",
                },
                {
                    "category": "Trip Delay",
                    "name": "Trip Delay Insurance",
                    "coverage": "Up to $500 per trip",
                    "min_delay": "6 hours",
                },
                {
                    "category": "Streaming & Cell Protection",
                    "name": "Cell Phone Protection",
                    "coverage": "$800 per claim",
                    "notes": "Must pay with the card, $50 deductible",
                },
            ],
            "Capital One Venture X": [
                {
                    "category": "Travel Insurance",
                    "name": "Trip Cancellation/Interruption",
                    "coverage": "Up to $2,000 per person",
                },
                {
                    "category": "Trip Delay",
                    "name": "Trip Delay Insurance",
                    "coverage": "$500 per person",
                    "min_delay": "6 hours",
                },
                {
                    "category": "Streaming & Cell Protection",
                    "name": "Cell Phone Protection",
                    "coverage": "$600 per claim",
                    "notes": "Must pay with Venture X, $50 deductible",
                },
            ],
        }

        for card_name, entries in protections.items():
            try:
                card = Card.objects.get(name__iexact=card_name)
            except Card.DoesNotExist:
                self.stdout.write(self.style.WARNING(f"Card '{card_name}' not found. Skipping."))
                continue

            for entry in entries:
                Protection.objects.get_or_create(
                    card=card,
                    category=entry["category"],
                    name=entry["name"],
                    defaults={
                        "coverage": entry.get("coverage", ""),
                        "min_delay": entry.get("min_delay", ""),
                        "notes": entry.get("notes", "")
                    }
                )
            self.stdout.write(self.style.SUCCESS(f"Loaded protections for {card_name}"))
