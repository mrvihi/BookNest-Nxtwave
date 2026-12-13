from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from store.models import Book, Order, OrderItem
from decimal import Decimal
User = get_user_model()
BOOKS = [
("The Silent Patient","Alex Michaelides","Fiction",399,"A gripping psychological thriller.",4.5),
("Atomic Habits","James Clear","Non-Fiction",499,"Small habits create remarkable results.",4.8),
("Wings of Fire","A. P. J. Abdul Kalam","Non-Fiction",299,"An inspiring autobiography.",4.7),
("The Jungle Book","Rudyard Kipling","Children",249,"A classic adventure in the jungle.",4.4),
("The Hobbit","J. R. R. Tolkien","Fiction",599,"A fantasy adventure.",4.8),
("Panchatantra Stories","Vishnu Sharma","Children",199,"Timeless stories and lessons.",4.3),
("The Alchemist","Paulo Coelho","Fiction",349,"A journey to follow your dreams.",4.5),
("Clean Code","Robert C. Martin","Academic",699,"A handbook of agile software craftsmanship.",4.6),
("Rich Dad Poor Dad","Robert Kiyosaki","Non-Fiction",399,"A popular personal finance introduction.",4.2),
("The Blue Umbrella","Ruskin Bond","Children",199,"A charming story from the hills.",4.4),
("The Psychology of Money","Morgan Housel","Non-Fiction",449,"Timeless lessons on wealth and behavior.",4.7),
("Introduction to Algorithms","Thomas H. Cormen","Academic",899,"A comprehensive algorithms textbook.",4.6),
]
class Command(BaseCommand):
    help = "Create demo users and sample books"
    def handle(self, *args, **kwargs):
        seller, _ = User.objects.get_or_create(username="seller", defaults={"email":"seller@booknest.local","user_type":"seller"})
        seller.user_type="seller"; seller.set_password("BookNest@123"); seller.save()
        reader, _ = User.objects.get_or_create(username="reader", defaults={"email":"reader@booknest.local","user_type":"reader"})
        reader.user_type="reader"; reader.set_password("BookNest@123"); reader.save()
        for i, row in enumerate(BOOKS):
            title, author, category, price, description, rating = row
            Book.objects.get_or_create(title=title, seller=seller, defaults={
                "author":author,"category":category,"price":Decimal(price),"description":description,
                "rating":rating,"total_reviews":100+i*7,
                "imageUrl":f"https://picsum.photos/seed/booknest{i+1}/300/420",
                "is_signed": i in [1,4,7,10]
            })
        self.stdout.write(self.style.SUCCESS("Seeded demo users and sample books."))
        self.stdout.write("Seller: seller / BookNest@123")
        self.stdout.write("Reader: reader / BookNest@123")
