"""Seed database with sample data for development."""
import asyncio
import random
from datetime import datetime, timedelta


SAMPLE_NAMES = [
    "Alice Smith", "Bob Jones", "Carol White", "David Brown", "Eve Davis",
    "Frank Miller", "Grace Wilson", "Henry Taylor", "Ivy Anderson", "Jack Thomas",
    "Karen Lee", "Leo Martinez", "Mia Garcia", "Noah Robinson", "Olivia Clark",
    "Paul Lewis", "Quinn Walker", "Ruby Hall", "Sam Young", "Tina King",
]

SAMPLE_REVIEWS = [
    {"rating": 5, "content": "Absolutely love this product! Best purchase I've made this year.", "sentiment": "positive"},
    {"rating": 5, "content": "Amazing customer service! They went above and beyond to help me.", "sentiment": "positive"},
    {"rating": 5, "content": "The product exceeded my expectations. Five stars!", "sentiment": "positive"},
    {"rating": 5, "content": "Outstanding quality and attention to detail. Very impressed.", "sentiment": "positive"},
    {"rating": 5, "content": "Great value for money. Will definitely buy again.", "sentiment": "positive"},
    {"rating": 4, "content": "Good quality and fast delivery. Would recommend to friends.", "sentiment": "positive"},
    {"rating": 4, "content": "Works as described. No complaints so far.", "sentiment": "positive"},
    {"rating": 4, "content": "Pretty good overall. Minor improvements could be made.", "sentiment": "positive"},
    {"rating": 4, "content": "Had some issues initially but support team resolved them quickly.", "sentiment": "positive"},
    {"rating": 3, "content": "Decent product but shipping took longer than expected.", "sentiment": "neutral"},
    {"rating": 3, "content": "It's okay. Nothing special but gets the job done.", "sentiment": "neutral"},
    {"rating": 3, "content": "Average quality for the price. Could be better.", "sentiment": "neutral"},
    {"rating": 2, "content": "Not great. Had some quality issues out of the box.", "sentiment": "negative"},
    {"rating": 2, "content": "Disappointed with the build quality. Expected more.", "sentiment": "negative"},
    {"rating": 1, "content": "Terrible experience. Product broke after one day.", "sentiment": "negative"},
    {"rating": 1, "content": "Worst purchase ever. Do not recommend.", "sentiment": "negative"},
]

SOURCES = ["widget", "email", "import", "api", "manual", "google", "yelp", "trustpilot"]
STATUSES = ["published", "published", "published", "published", "published", "pending", "hidden"]


async def seed_database():
    """Create sample data for development and testing."""
    import sys
    sys.path.insert(0, ".")

    from app.core.database import get_db
    from app.models.user import User, UserRole
    from app.models.organization import Organization
    from app.models.review import Review, ReviewStatus
    from app.models.widget import Widget, WidgetType
    from app.models.subscription import Plan, Subscription, SubscriptionStatus
    from app.models.integration import Integration, IntegrationType
    from app.services.auth_service import AuthService

    async for db in get_db():
        print("Seeding database...")

        # Create admin user with organization
        admin = await AuthService.register(
            db,
            name="Admin User",
            email="admin@reviewhub.io",
            password="admin123",
            organization_name="ReviewHub Demo",
        )
        print(f"  Created admin user: {admin.email}")

        org_id = admin.organization_id

        # Create additional team members
        for i, role in enumerate([UserRole.ADMIN, UserRole.MEMBER, UserRole.VIEWER]):
            member = User(
                email=f"user{i}@reviewhub.io",
                name=f"Team Member {i+1}",
                hashed_password="$2b$12$placeholder",
                role=role,
                organization_id=org_id,
                is_active=True,
            )
            db.add(member)

        print("  Created 3 team members")

        # Create 100 sample reviews
        reviews = []
        for i in range(100):
            template = random.choice(SAMPLE_REVIEWS)
            days_ago = random.randint(0, 180)
            review = Review(
                organization_id=org_id,
                author_name=random.choice(SAMPLE_NAMES),
                author_email=f"customer{i}@example.com",
                rating=template["rating"],
                title=random.choice(["Great!", "Good", "OK", "Excellent", "Bad", "Love it", "Meh", None]),
                content=template["content"],
                sentiment=template["sentiment"],
                status=random.choice([ReviewStatus.PUBLISHED, ReviewStatus.PUBLISHED,
                                      ReviewStatus.PUBLISHED, ReviewStatus.PENDING,
                                      ReviewStatus.HIDDEN]),
                source=random.choice(SOURCES),
                is_verified=random.random() > 0.7,
                created_at=datetime.utcnow() - timedelta(days=days_ago, hours=random.randint(0, 23)),
            )
            reviews.append(review)

        db.add_all(reviews)
        print(f"  Created {len(reviews)} reviews")

        # Create widgets
        widgets = []
        for wtype in [WidgetType.INLINE, WidgetType.CAROUSEL, WidgetType.GRID, WidgetType.BADGE]:
            widget = Widget(
                organization_id=org_id,
                name=f"{wtype.value.title()} Widget",
                widget_type=wtype,
                max_reviews=10,
                config={
                    "theme": random.choice(["light", "dark"]),
                    "accentColor": random.choice(["#6366f1", "#ec4899", "#10b981", "#f59e0b"]),
                    "showAvatar": True,
                    "showDate": True,
                    "showRating": True,
                },
                is_active=True,
            )
            widgets.append(widget)

        db.add_all(widgets)
        print(f"  Created {len(widgets)} widgets")

        # Create integrations
        integrations = []
        for int_type in [IntegrationType.SLACK, IntegrationType.WEBHOOK, IntegrationType.ZAPIER]:
            integration = Integration(
                organization_id=org_id,
                name=f"{int_type.value.title()} Integration",
                integration_type=int_type,
                config={"url": f"https://hooks.example.com/{int_type.value}"},
                is_active=True,
            )
            integrations.append(integration)

        db.add_all(integrations)
        print(f"  Created {len(integrations)} integrations")

        # Create subscription
        subscription = Subscription(
            organization_id=org_id,
            plan_id=2,
            status=SubscriptionStatus.ACTIVE,
            current_period_start=datetime.utcnow(),
            current_period_end=datetime.utcnow() + timedelta(days=30),
            cancel_at_period_end=False,
        )
        db.add(subscription)
        print("  Created subscription")

        await db.commit()
        print("")
        print("=== Seed Complete ===")
        print(f"  Organization: ReviewHub Demo (id={org_id})")
        print(f"  Users: 4 (1 admin, 1 admin, 1 member, 1 viewer)")
        print(f"  Reviews: 100")
        print(f"  Widgets: 4")
        print(f"  Integrations: 3")
        print(f"  Subscription: Pro (active)")
        break


if __name__ == "__main__":
    asyncio.run(seed_database())
