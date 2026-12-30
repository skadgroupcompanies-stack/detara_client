from django.http import HttpResponse
class DemoCorsMiddleware:
    def __init__(self,get_response):self.get_response=get_response
    def __call__(self,request):
        if request.method=='OPTIONS': response=HttpResponse(status=204)
        else: response=self.get_response(request)
        origin=request.headers.get('Origin','')
        if origin in ['http://localhost:3000','http://127.0.0.1:3000','http://localhost:3001']:
            response['Access-Control-Allow-Origin']=origin
            response['Access-Control-Allow-Methods']='GET,POST,PATCH,PUT,OPTIONS'
            response['Access-Control-Allow-Headers']='Content-Type,X-Demo-Admin'
        return response
