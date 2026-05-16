from django.http.response import HttpResponse, JsonResponse

from .models import Post
from .schemas import PostListOut, PostOut


def post_list(request):
    try:
        posts = Post.objects.all()
        data = PostListOut(posts=[PostOut.model_validate(post) for post in posts])
        return JsonResponse(data.model_dump(mode="json"), safe=False)
    except Exception as e:
        return HttpResponse(f"An error occurred: {str(e)}", status=500)


def post_detail(request, id):
    try:
        post = Post.published.get(id=id)
        data = PostOut.model_validate(post)
        return JsonResponse(data.model_dump(mode="json"))
    except Post.DoesNotExist:
        return HttpResponse("Post not found", status=404)
    except Exception as e:
        return HttpResponse(f"An error occurred: {str(e)}", status=500)
