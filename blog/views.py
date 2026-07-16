from django.db.models import Count, Sum, OuterRef, Subquery
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.request import Request
from blog.models import Post
from blog.serializers import (
    NaivePostSerializer,
    OptimizedPostSerializer,
    AdvancedPostSerializer
)


@api_view(['GET'])
def posts_naive(request: Request) -> Response:
    """
    Naive endpoint displaying the N+1 problem.
    Fetches posts, and let the serializer fetch authors and comment counts
    for each post, causing 1 + 200 + 200 = 401 queries.
    """
    posts = Post.objects.all()
    serializer = NaivePostSerializer(posts, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def posts_optimized(request: Request) -> Response:
    """
    Optimized endpoint using select_related for authors and annotate for comments count.
    Executes exactly 1 query to fetch posts, authors, and comment counts.
    """
    posts = Post.objects.select_related('author').annotate(
        comment_count=Count('comments')
    )
    serializer = OptimizedPostSerializer(posts, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def posts_advanced(request: Request) -> Response:
    """
    Advanced optimized endpoint including total views for the author of each post.
    Uses select_related, annotate for comment count, and Subquery to compute
    total views of the author's posts, executing in 1 query.
    """
    # Subquery to aggregate the total views of all posts for a given author
    author_views_subquery = Post.objects.filter(
        author_id=OuterRef('author_id')
    ).values('author_id').annotate(
        total_views=Sum('views')
    ).values('total_views')

    posts = Post.objects.select_related('author').annotate(
        comment_count=Count('comments'),
        total_author_views=Subquery(author_views_subquery)
    )
    
    serializer = AdvancedPostSerializer(posts, many=True)
    return Response(serializer.data)
