from app import app, attach_hashtags
from models import db, User, Publication, Skill, Group, GroupMember, Message, Comment, Like, BookingSession, SessionRequest, Calendar, Notification, Follow
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta, timezone
import random
import argparse

def seed_data(reset=False):
    with app.app_context():
        if reset:
            print("Cleaning old data...")
            db.drop_all()
            db.create_all()
        else:
            db.create_all()
            existing_users = User.query.count()
            existing_publications = Publication.query.count()
            if existing_users > 1 or existing_publications > 0:
                print("⚠️  La base contient déjà des données. Aucun reset effectué.")
                print("Utilisez: python seed_data.py --reset  pour vider puis re-remplir.")
                return

        print("Creating Admin...")
        admin = User(
            username='admin',
            email='admin@edushare.com',
            password=generate_password_hash('admin123', method='scrypt'),
            role='admin',
            status='Administrateur',
            interests='Informatique & Technologie,Business & Entrepreneuriat',
            level='Avancé',
            objective='Les deux',
            preferred_format='Articles,Groupes',
            onboarding_done=True
        )
        db.session.add(admin)

        # Create 5 Regular Users (3 Responsibles + 2 Regular Users)
        users_data = [
            {
                "username": "Sophie_Dev",
                "email": "sophie@edushare.com",
                "password": "sophie123",
                "bio": "Développeuse Fullstack passionnée | 5 ans d'expérience",
                "is_responsible": True,
                "rating": 4.8,
                "availability_start": "09:00",
                "availability_end": "17:00",
                "status": "Professionnel actif",
                "interests": "Informatique & Technologie,Business & Entrepreneuriat",
                "level": "Avancé",
                "objective": "Partager",
                "preferred_format": "Vidéos,Sessions live"
            },
            {
                "username": "Marc_Maths",
                "email": "marc@edushare.com",
                "password": "marc123",
                "bio": "Professeur de mathématiques | Expert en algèbre et géométrie",
                "is_responsible": True,
                "rating": 4.9,
                "availability_start": "14:00",
                "availability_end": "20:00",
                "status": "Enseignant / Formateur",
                "interests": "Mathématiques & Sciences,Développement Personnel",
                "level": "Avancé",
                "objective": "Les deux",
                "preferred_format": "Articles,Sessions live"
            },
            {
                "username": "Elena_Design",
                "email": "elena@edushare.com",
                "password": "elena123",
                "bio": "Designer UX/UI | Figma addict | Créativité sans limites",
                "is_responsible": True,
                "rating": 4.7,
                "availability_start": "10:00",
                "availability_end": "18:00",
                "status": "Freelance / Indépendant",
                "interests": "Art & Design,Informatique & Technologie",
                "level": "Intermédiaire",
                "objective": "Partager",
                "preferred_format": "Vidéos,Groupes"
            },
            {
                "username": "Jean_Etudiant",
                "email": "jean@edushare.com",
                "password": "jean123",
                "bio": "Étudiant en informatique - Apprendre et partager",
                "is_responsible": False,
                "rating": 3.5,
                "availability_start": "10:00",
                "availability_end": "22:00",
                "status": "Étudiant",
                "interests": "Informatique & Technologie,Mathématiques & Sciences",
                "level": "Débutant",
                "objective": "Apprendre",
                "preferred_format": "Articles,Vidéos"
            },
            {
                "username": "Marie_Designer",
                "email": "marie@edushare.com",
                "password": "marie123",
                "bio": "Intéressée par le design | Cherche à apprendre",
                "is_responsible": False,
                "rating": 4.0,
                "availability_start": "11:00",
                "availability_end": "21:00",
                "status": "En reconversion professionnelle",
                "interests": "Art & Design,Développement Personnel",
                "level": "Débutant",
                "objective": "Apprendre",
                "preferred_format": "Vidéos,Groupes"
            }
        ]

        users = []
        print("Creating Users...")
        for user_data in users_data:
            user = User(
                username=user_data["username"],
                email=user_data["email"],
                password=generate_password_hash(user_data["password"], method='scrypt'),
                role='user',
                is_responsible=user_data["is_responsible"],
                bio=user_data["bio"],
                rating=user_data["rating"],
                availability_start=user_data["availability_start"],
                availability_end=user_data["availability_end"],
                profile_pic='default.jpg',
                status=user_data["status"],
                interests=user_data["interests"],
                level=user_data["level"],
                objective=user_data["objective"],
                preferred_format=user_data["preferred_format"],
                onboarding_done=True
            )
            db.session.add(user)
            users.append(user)
        db.session.commit()

        # Create follow relationships
        db.session.add(Follow(follower_id=users[3].id, followed_id=users[0].id))
        db.session.add(Follow(follower_id=users[3].id, followed_id=users[1].id))
        db.session.add(Follow(follower_id=users[4].id, followed_id=users[2].id))
        db.session.commit()

        # Create Skills for Responsibles
        print("Creating Skills...")
        skills_data = {
            users[0]: ["Python", "Flask", "React", "Docker"],
            users[1]: ["Algèbre", "Géométrie", "Calcul"],
            users[2]: ["Figma", "Adobe XD", "UI Design"]
        }

        for user, skill_names in skills_data.items():
            for skill_name in skill_names:
                skill = Skill(
                    name=skill_name,
                    description=f"Expert en {skill_name}",
                    user_id=user.id,
                    responsible_id=user.id,
                    approved=True,
                    approval_status='approved'
                )
                db.session.add(skill)
        db.session.commit()

        # Create Groups
        print("Creating Groups...")
        groups = []
        groups_data = [
            ("Club Python Avancé", "Développement web avec Python et Flask", users[0], 15),
            ("Maths pour Tous", "Algèbre et géométrie faciles à comprendre", users[1], 20),
            ("UX/UI Design Studio", "Créons ensemble des interfaces magnifiques", users[2], 12),
        ]

        for g_name, g_desc, resp, max_members in groups_data:
            skill = resp.user_skills[0]
            group = Group(
                name=g_name,
                description=g_desc,
                responsible_id=resp.id,
                skill_id=skill.id,
                max_members=max_members
            )
            db.session.add(group)
            groups.append(group)
        db.session.commit()

        # Add Group Members
        print("Adding Group Members...")
        GroupMember.query.delete()
        for i, group in enumerate(groups):
            # Ajouter le responsable
            gm = GroupMember(group_id=group.id, user_id=group.responsible_id, joined_at=datetime.now(timezone.utc))
            db.session.add(gm)
            # Ajouter d'autres membres
            for user in users[3:5]:
                gm = GroupMember(group_id=group.id, user_id=user.id, joined_at=datetime.now(timezone.utc))
                db.session.add(gm)
        db.session.commit()

        # Create Publications
        print("Creating Publications...")
        publications_data = [
            (users[0], "Débuter avec Flask", 
             "Flask est un excellent micro-framework pour débuter en développement web avec Python. Découvrez comment créer votre première application en 10 minutes ! #Flask #Python #WebDev", 
             "Informatique", None, True),
            (users[0], "Docker pour Débutants",
             "Docker révolutionne la façon dont nous déployons nos applications. Ce guide complet vous expliquera les conteneurs et comment les utiliser. #Docker #DevOps #Cloud",
             "Informatique", None, True),
            (users[1], "Le Théorème de Pythagore Expliqué",
             "Une explication simple et visuelle du théorème de Pythagore avec des exemples concrets pour mieux comprendre. #Maths #Geometrie #Apprentissage",
             "Mathématiques", None, True),
            (users[1], "Alg bre Linéaire Avancée",
             "Matrices, vecteurs et espaces vectoriels - tout ce que vous devez savoir pour progresser en maths avancées. #Algebre #Mathematiques #Etudes",
             "Mathématiques", None, True),
            (users[2], "Principes Fondamentaux de l'UI",
             "La hiérarchie visuelle, l'alignement et l'espacement sont les piliers d'une bonne interface utilisateur. #UIDesign #UX #Figma",
             "Art & Design", None, True),
            (users[2], "Design System : Comment l'Implémenter",
             "Créez un système de design cohérent pour votre équipe et vos produits numériques. #DesignSystem #ProductDesign #UI",
             "Art & Design", None, True),
            (users[3], "Mon Premier Projet Python",
             "Je partage mon expérience en créant un premier projet Python complet du début à la fin. #Python #ProjetEtudiant #Code",
             "Informatique", None, True),
            (users[4], "Apprendre le Design d'Interface",
             "Mes premiers pas dans le monde du design UX/UI et les leçons que j'ai apprises. #UXUI #DesignDebutant #Creativite",
             "Art & Design", None, True),
        ]

        publications = []
        for author, title, content, cat, video, approved in publications_data:
            now = datetime.now(timezone.utc)
            pub = Publication(
                title=title,
                content=content,
                category=cat,
                video_url=video,
                user_id=author.id,
                approved=approved,
                approval_status='approved' if approved else 'pending',
                timestamp=now - timedelta(days=random.randint(1, 30))
            )
            db.session.add(pub)
            db.session.flush()
            attach_hashtags(pub, f"{title} {content}")
            publications.append(pub)
        db.session.commit()

        # Add Comments
        print("Adding Comments...")
        comments_data = [
            (publications[0], users[3], "Super utile, merci pour cette explication claire !"),
            (publications[0], users[4], "C'est exactement ce qu'il me fallait pour commencer"),
            (publications[1], users[1], "Excellent tuto, très bien structuré"),
            (publications[2], users[0], "Bravo pour cette explication simple"),
            (publications[3], users[2], "Très informatif, j'ai beaucoup appris"),
            (publications[4], users[3], "Enfin une explication que je comprends !"),
            (publications[5], users[4], "Un guide praique et utile"),
            (publications[6], users[0], "Belle première publication !"),
            (publications[7], users[2], "Bonne initiative d'apprentissage"),
        ]

        for pub, commenter, text in comments_data:
            comment = Comment(
                content=text,
                user_id=commenter.id,
                publication_id=pub.id,
                timestamp=datetime.now(timezone.utc) - timedelta(days=random.randint(1, 20))
            )
            db.session.add(comment)
        db.session.commit()

        # Add Likes
        print("Adding Likes...")
        for pub in publications[:5]:
            for user in users[3:5]:
                like = Like(user_id=user.id, publication_id=pub.id)
                db.session.add(like)
        db.session.commit()

        # Create Private Messages
        print("Creating Private Messages...")
        messages_data = [
            (users[3], users[0], "Salut Sophie ! J'aimerais bien te demander comment débuter avec Flask."),
            (users[0], users[3], "Bien sûr ! Je t'envoie un lien vers mon dernier tutoriel."),
            (users[3], users[0], "Merci beaucoup, c'est super utile !"),
            (users[4], users[2], "Coucou Elena ! Je suis très intéressée par ton groupe de design."),
            (users[2], users[4], "Salut Marie ! Super, bienvenue ! On se rencontre quand ?"),
            (users[4], users[2], "Demain 15h ça te dit ?"),
            (users[3], users[1], "Professeur Marc, pouvez-vous m'aider pour mon exercice de géométrie ?"),
            (users[1], users[3], "Bien sûr ! Montre-moi ce que tu as fait jusqu'à présent."),
        ]

        for sender, receiver, content in messages_data:
            message = Message(
                sender_id=sender.id,
                receiver_id=receiver.id,
                content=content,
                timestamp=datetime.now(timezone.utc) - timedelta(hours=random.randint(1, 72))
            )
            db.session.add(message)
        db.session.commit()

        # Create 1:1 Booking Sessions
        print("Creating Booking Sessions...")
        booking_sessions = [
            BookingSession(
                requester_id=users[3].id,
                responsible_id=users[0].id,
                status='accepted',
                scheduled_time=datetime.now(timezone.utc) + timedelta(days=2, hours=3)
            ),
            BookingSession(
                requester_id=users[4].id,
                responsible_id=users[2].id,
                status='pending',
                scheduled_time=datetime.now(timezone.utc) + timedelta(days=4, hours=1)
            ),
            BookingSession(
                requester_id=users[3].id,
                responsible_id=users[1].id,
                status='completed',
                scheduled_time=datetime.now(timezone.utc) - timedelta(days=3),
                res_rating=5,
                res_comment="Session claire et très utile.",
                user_rating=5,
                user_comment="Participant motivé et sérieux."
            ),
        ]
        db.session.add_all(booking_sessions)
        db.session.commit()

        # Create Calendar Sessions
        print("Creating Calendar Sessions...")
        calendar_sessions = [
            Calendar(
                responsible_id=users[0].id,
                skill_id=users[0].user_skills[0].id,
                group_id=groups[0].id,
                session_date=datetime.now(timezone.utc) + timedelta(days=1, hours=5),
                description="Atelier pratique Flask: routes, templates et base de données.",
                location="Salle virtuelle Google Meet",
                max_participants=12,
            ),
            Calendar(
                responsible_id=users[1].id,
                skill_id=users[1].user_skills[0].id,
                group_id=groups[1].id,
                session_date=datetime.now(timezone.utc) + timedelta(days=3, hours=2),
                description="Séance d'algèbre avec exercices corrigés en direct.",
                location="Classe en ligne Zoom",
                max_participants=18,
            ),
            Calendar(
                responsible_id=users[2].id,
                skill_id=users[2].user_skills[0].id,
                group_id=groups[2].id,
                session_date=datetime.now(timezone.utc) + timedelta(days=5, hours=4),
                description="Workshop UI Design: hiérarchie visuelle et composants modernes.",
                location="Discord communauté EduShare",
                max_participants=14,
            ),
        ]
        db.session.add_all(calendar_sessions)
        db.session.commit()

        # Create Session Requests for Calendar Sessions
        print("Creating Session Requests...")
        session_requests = [
            SessionRequest(
                calendar_id=calendar_sessions[0].id,
                user_id=users[3].id,
                status='accepted',
                requested_at=datetime.now(timezone.utc) - timedelta(hours=12)
            ),
            SessionRequest(
                calendar_id=calendar_sessions[1].id,
                user_id=users[4].id,
                status='pending',
                requested_at=datetime.now(timezone.utc) - timedelta(hours=4)
            ),
            SessionRequest(
                calendar_id=calendar_sessions[2].id,
                user_id=users[3].id,
                status='accepted',
                requested_at=datetime.now(timezone.utc) - timedelta(hours=9)
            ),
        ]
        db.session.add_all(session_requests)
        db.session.commit()

        # Create Notifications
        print("Creating Notifications...")
        notifications = [
            Notification(
                user_id=users[3].id,
                content="Votre session avec Sophie_Dev a été acceptée.",
                link='/manage_sessions',
                is_read=False,
                timestamp=datetime.now(timezone.utc) - timedelta(hours=2)
            ),
            Notification(
                user_id=users[4].id,
                content="Elena_Design a répondu à votre message privé.",
                link=f'/conversation/{users[2].id}',
                is_read=False,
                timestamp=datetime.now(timezone.utc) - timedelta(hours=6)
            ),
            Notification(
                user_id=users[0].id,
                content="Jean_Etudiant a rejoint votre atelier Flask.",
                link='/manage_sessions',
                is_read=True,
                timestamp=datetime.now(timezone.utc) - timedelta(hours=10)
            ),
            Notification(
                user_id=users[1].id,
                content="Nouvelle demande pour votre session d'algèbre.",
                link='/manage_sessions',
                is_read=False,
                timestamp=datetime.now(timezone.utc) - timedelta(hours=1)
            ),
            Notification(
                user_id=users[2].id,
                content="Votre publication sur le design system gagne en visibilité.",
                link='/',
                is_read=True,
                timestamp=datetime.now(timezone.utc) - timedelta(days=1)
            ),
        ]
        db.session.add_all(notifications)
        db.session.commit()

        print("\n" + "="*60)
        print("✅ SEEDING COMPLETE!")
        print("="*60)
        print("\n📋 USER CREDENTIALS:\n")
        print("ADMIN:")
        print("  Email: admin@edushare.com")
        print("  Password: admin123\n")
        for i, user_data in enumerate(users_data, 1):
            print(f"USER {i} {'(RESPONSABLE)' if user_data['is_responsible'] else '(REGULAR)'}:")
            print(f"  Email: {user_data['email']}")
            print(f"  Password: {user_data['password']}\n")
        print("="*60 + "\n")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Seed EduShare database.')
    parser.add_argument(
        '--reset',
        action='store_true',
        help='Drop all tables before seeding (destructive).'
    )
    args = parser.parse_args()
    seed_data(reset=args.reset)
