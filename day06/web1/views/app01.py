from django.shortcuts import render, redirect

def login(request):
    if request.method == 'GET':
        return render(request, 'index.html')
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        print(username, password)
        return redirect("/home")

def sms_login(request):
    if request.method == 'GET':
        return render(request, 'sms_login.html')
    if request.method == 'POST':
        phone = request.POST['phone']
        code = request.POST['code']
        print(phone, code)
        return redirect("/home")