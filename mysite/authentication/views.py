# from django.shortcuts import render, redirect
# from django.contrib.auth.forms import AuthenticationForm
# from django.contrib.auth import authenticate, login, logout
# from django.contrib.auth.decorators import login_required

# def login_view(request):
#     if request.method == 'POST':
#         form = AuthenticationForm(request=request, data=request.POST)
#         if form.is_valid():
#             username = form.cleaned_data.get('username')
#             password = form.cleaned_data.get('password')
#             user = authenticate(username=username, password=password)
#             if user is not None:
#                 login(request, user)
#                 return redirect('/marketshare')
#             else:
#                 return redirect('')
#         else:
#             return redirect('')
#     form = AuthenticationForm()
#     return render(request = request,
#                     template_name = "authentication/login.html",
#                     context={"form":form})

# @login_required()
# def logout_view(request):
#     logout(request)
#     return redirect('login')


# # Create your views here.
