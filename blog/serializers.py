from rest_framework import serializers
from blog.models import Post


class NaivePostSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.name')
    # Using a serializer method field to explicitly show the naive loop/method call that triggers queries
    comment_count = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ['id', 'title', 'author_name', 'comment_count']

    def get_comment_count(self, obj: Post) -> int:
        # This triggers a new query for each post because comments are not preloaded
        return obj.comments.count()


class OptimizedPostSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.name')
    # Reads the annotated 'comment_count' field from the database query
    comment_count = serializers.IntegerField()

    class Meta:
        model = Post
        fields = ['id', 'title', 'author_name', 'comment_count']


class AdvancedPostSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.name')
    # Reads the annotated 'comment_count' and 'total_author_views' fields
    comment_count = serializers.IntegerField()
    total_author_views = serializers.IntegerField()

    class Meta:
        model = Post
        fields = ['id', 'title', 'author_name', 'comment_count', 'total_author_views']
