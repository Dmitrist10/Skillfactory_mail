# from django.shortcuts import render
# from django.http import HttpResponseRedirect

from typing import Any

from django.views.generic import ListView, DetailView, TemplateView, UpdateView, DeleteView, CreateView

from .models import Article, News, Author, Category, Category_Subscription
from .Filters import NewsFilter, ArticleFilter, AuthorFilter
from .forms import *

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.decorators import login_required

from django.urls import reverse_lazy
from django.shortcuts import redirect


from django.http import HttpRequest, HttpResponse
from datetime import datetime

MAX_Posts_PER_DAY = 10


class HomePage(TemplateView):
    template_name = "newsportal/home.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)

        context["best_Author"] = Author.objects.order_by("-rating").first()
        context["best_News"] = News.objects.order_by("-rating").first()
        # context["newest_Article"] = Article.objects.order_by(
        #     "-creation_date").first()
        context["best_Article"] = Article.objects.order_by(
            "-rating").first()

        context['is_not_premium'] = not self.request.user.groups.filter(
            name='premium').exists()

        return context


class MyPage(LoginRequiredMixin, TemplateView):
    template_name = "newsportal/mypage.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context['is_premium'] = self.request.user.groups.filter(
            name='premium').exists()
        context['is_not_author'] = not self.request.user.groups.filter(
            name='author').exists()

        return context


class Article_Detail(DetailView):
    model = Article
    template_name = "newsportal/Article/Article_Details.html"
    context_object_name = 'article'


class Article_List(ListView):
    model = Article
    context_object_name = 'articles'
    template_name = "newsportal/Article/Article_List.html"
    ordering = ["-creation_date"]
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        self.filter = ArticleFilter(self.request.GET, queryset)
        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filterset'] = self.filter
        return context


class Articles_Form_Create(PermissionRequiredMixin, LoginRequiredMixin, CreateView):
    permission_required = ('newsportal.add_article')

    form_class = ArticleForm
    model = Article

    template_name = "newsportal/Article/Article_edit.html"

    def get(self, request: HttpRequest, *args: str, **kwargs: Any) -> HttpResponse:

        today = datetime.now().date()
        articles_Today = Article.objects.filter(creation_date__gt=today).count()
        news_Today = News.objects.filter(creation_date__gt=today).count()

        if articles_Today + news_Today >= MAX_Posts_PER_DAY:
            return HttpResponse("you have reached your daily limit")

        return super().get(request, *args, **kwargs)

    def form_valid(self, form):
        author, created = Author.objects.get_or_create(user=self.request.user)
        form.instance.author = author

        return super().form_valid(form)

class Articles_Form_Edit(PermissionRequiredMixin, LoginRequiredMixin, UpdateView):
    permission_required = ('newsportal.change_article')

    form_class = ArticleForm
    model = Article

    template_name = "newsportal/Article/Article_edit.html"

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_superuser:
            return queryset
        return queryset.filter(author__user=self.request.user)

class Articles_Form_Delete(PermissionRequiredMixin, LoginRequiredMixin, DeleteView):
    permission_required = ('newsportal.delete_article')

    model = Article
    context_object_name = 'article'

    template_name = "newsportal/Article/Article_Delete.html"
    success_url = reverse_lazy('Article_List')

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_superuser:
            return queryset
        return queryset.filter(author__user=self.request.user)








class New_Detail(DetailView):
    model = News
    template_name = "newsportal/News/News_Details.html"
    context_object_name = 'new'

class New_List(ListView):
    model = News
    template_name = "newsportal/News/News_List.html"
    context_object_name = 'news'
    ordering = ["-creation_date"]
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        self.filter = NewsFilter(self.request.GET, queryset)
        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filterset'] = self.filter
        return context
    
class News_Form_Create(PermissionRequiredMixin , LoginRequiredMixin, CreateView):
    permission_required = ('newsportal.add_news')

    form_class = NewsForm
    model = News

    template_name = "newsportal/News/News_edit.html"

    def get(self, request: HttpRequest, *args: str, **kwargs: Any) -> HttpResponse:

        today = datetime.now().date()
        articles_Today = Article.objects.filter(
            creation_date__gt=today).count()
        news_Today = News.objects.filter(creation_date__gt=today).count()

        if articles_Today + news_Today >= MAX_Posts_PER_DAY:
            return HttpResponse("you have reached your daily limit")

        return super().get(request, *args, **kwargs)


    def form_valid(self, form):
        author = Author.objects.get_or_create(user=self.request.user)
        form.instance.author = author
        return super().form_valid(form)

class News_Form_Edit(PermissionRequiredMixin , LoginRequiredMixin, UpdateView):
    permission_required = ('newsportal.change_news')


    form_class = NewsForm
    model = News


    template_name = "newsportal/News/News_edit.html"

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_superuser:
            return queryset
        return queryset.filter(author__user=self.request.user)

class News_Form_Delete(PermissionRequiredMixin, LoginRequiredMixin, DeleteView):
    permission_required = ('newsportal.delete_news')

    model = News
    context_object_name = 'new'

    template_name = "newsportal/News/News_Delete.html"
    success_url = reverse_lazy('New_List')

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_superuser:
            return queryset
        return queryset.filter(author__user=self.request.user)
    







class Author_Detail(DetailView):
    model = Author
    template_name = "newsportal/Author/Author_Details.html"
    context_object_name = 'author'

class Author_List(ListView):
    model = Author
    template_name = "newsportal/Author/Author_List.html"
    context_object_name = 'authors'
    ordering = ["-rating"]
    paginate_by = 3

    def get_queryset(self):
        queryset = super().get_queryset()
        self.filter = AuthorFilter(self.request.GET, queryset)
        return self.filter.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filterset'] = self.filter
        return context







class Category_Details(DetailView):
    model = Category
    template_name = "newsportal/Category/Category_Details.html"
    context_object_name = 'category'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        category = self.get_object()
        is_subscribed = False
        if self.request.user.is_authenticated:
            is_subscribed = Category_Subscription.objects.filter(
                user=self.request.user, category=category).exists()
        context['is_subscribed'] = is_subscribed
        return context

class Category_List(ListView):
    model = Category
    template_name = "newsportal/Category/Category_List.html"
    context_object_name = 'category'
    # ordering = ["-rating"]
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        self.filter = AuthorFilter(self.request.GET, queryset)
        return self.filter.qs

    # def get_context_data(self, **kwargs):
    #     context = super().get_context_data(**kwargs)
    #     context['filterset'] = self.filter
    #     return context











@login_required
def upgrade_me(request):
    user = request.user
    premium_group = Group.objects.get(name='premium')
    if not request.user.groups.filter(name='premium').exists():
        premium_group.user_set.add(user)

    return redirect('/')

@login_required
def startAuthor(request):
    user = request.user
    author_group = Group.objects.get(name='author')
    if not request.user.groups.filter(name='author').exists():
        author_group.user_set.add(user)

    return redirect('/')





# def SentMails(Category : Category, article : Article):
#     subscribers = Category_Subscription.objects.all().filter(category=Category)


#     # send_mail(
#     #     # имя клиента и дата записи будут в теме для удобства
#     #     subject=f'{appointment.client_name} {appointment.date.strftime("%Y-%M-%d")}',
#     #     message=appointment.message,  # сообщение с кратким описанием проблемы
#     #     # здесь указываете почту, с которой будете отправлять (об этом попозже)
#     #     from_email='peterbadson@yandex.ru',
#     #     # здесь список получателей. Например, секретарь, сам врач и т. д.
#     #     recipient_list=[]
#     # )
#     for s in subscribers:
#         html_content = render_to_string(
#             'newsportal/mails/newArticleInCategoryMail.html',
#             {
#                 'article': article,
#                 'user': s.user
#             }
#         )

#         msg = EmailMultiAlternatives(
#             subject= f"A new Article in category {Category.name} just came out!",
#             body=f"Articles Title '{article.title}'",
#             from_email='Stumpfa84@gmail.com',
#             to=[s.user.email]
#         )
#         msg.attach_alternative(html_content, "text/html") 
#         msg.send() 


@login_required
def Category_ChangeSubscriptionStatus(request, pk):
    user = request.user
    category = Category.objects.get(pk=pk)
    category_subscription, created = Category_Subscription.objects.get_or_create(
        user=user,
        category=category,
    )

    if created:
        category_subscription.save() # Subscribet
    else:
        category_subscription.delete() # Unsubscribet

    return redirect("/")



# def create_New(request):
#     form = NewsForm()

#     if request.method == "POST":
#         form = NewsForm(request.POST)
#         if form.is_valid:
#             form.save()
#             return HttpResponseRedirect("/main/news")

#     return render(request, "newsportal/News/News_edit.html", {'form': form})

# def create_Article(request):
#     form = ArticleForm()

#     if request.method == "POST":
#         form = ArticleForm(request.POST)
#         if form.is_valid:
#             form.save()
#             return HttpResponseRedirect("/main/articles")

#     return render(request, "newsportal/Article/Article_edit.html", {'form': form})
