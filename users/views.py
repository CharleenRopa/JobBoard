from django.views import View
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from posts import urls
from .form import LoginForm
from django.contrib.auth.forms import UserCreationForm
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.middleware.csrf import get_token


@method_decorator(csrf_exempt, name='dispatch')
class LoginViews(View):
    form_class = LoginForm
    template_name = 'users/login.html'
    DEFAULT_OTP = '0000'   # default OTP as requested

    def get(self, request, *args, **kwargs):
        form = self.form_class()
        token = get_token(request)
        print("Server CSRF token:", token)
        print("CSRF cookie:", request.COOKIES.get('csrftoken'))
        response = render(request, self.template_name, {'form': form, 'otp_pending': False})
        print("Response cookies:", response.cookies)
        return response

    def post(self, request, *args, **kwargs):
        # OTP submission flow
        if 'otp' in request.POST:
            posted_otp = request.POST.get('otp', '').strip()
            print("OTP submitted:", posted_otp)

            # Must have otp_pending session flag
            if not request.session.get('otp_pending') or 'pending_user_id' not in request.session:
                print("No OTP pending or session expired")
                form = self.form_class()
                form.add_error(None, 'Session expired or no OTP requested. Please log in again.')
                context = {'form': form, 'otp_pending': False}
                return render(request, self.template_name, context)

            expected_otp = request.session.get('otp_code', self.DEFAULT_OTP)
            if posted_otp == expected_otp:
                # OTP correct → log the user in
                user_id = request.session.pop('pending_user_id')
                from django.contrib.auth import get_user_model
                User = get_user_model()
                try:
                    user = User.objects.get(id=user_id)
                    login(request, user)
                    # clear OTP session markers
                    request.session.pop('otp_pending', None)
                    request.session.pop('otp_code', None)
                    print(f"User {user.username} logged in successfully after OTP")
                    url = reverse('posts:landing')
                    return redirect(url)
                except Exception as e:
                    print(f"Error during OTP login: {e}")
                    form = self.form_class()
                    context = {
                        'form': form,
                        'otp_pending': False,
                        'non_field_error': 'OTP validated but error logging in. Please try again.'
                    }
                    return render(request, self.template_name, context)
            else:
                print("Invalid OTP entered")
                form = self.form_class()
                context = {
                    'form': form,
                    'otp_pending': True,
                    'message': 'OTP sent successfully',
                    'otp_error': 'Invalid OTP. Please try again.'
                }
                return render(request, self.template_name, context)

        # Credential login flow
        form = self.form_class(data=request.POST)
        print("Form data:", request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            print(f"Authentication result for {username}: {user}")

            if user is not None:
                # Do NOT log in yet, only set OTP pending
                request.session['otp_pending'] = True
                request.session['otp_code'] = self.DEFAULT_OTP
                request.session['pending_user_id'] = user.id
                print(f"Credentials valid. OTP sent (simulation) to user {username}")
                context = {
                    'form': form,
                    'otp_pending': True,
                    'message': 'OTP sent successfully'
                }
                return render(request, self.template_name, context)
            else:
                print(f"Authentication failed for username: {username}")
                form.add_error(None, 'Invalid username or password')

        context = {'form': form, 'otp_pending': request.session.get('otp_pending', False)}
        return render(request, self.template_name, context)

@method_decorator(csrf_exempt, name='dispatch')
class SignUpView(View):
    template_name = "users/signup.html"
    form_class = UserCreationForm

    def get(self, request ):
        form = self.form_class()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)

            # Show OTP UI after successful signup
            return render(
                request,
                self.template_name,
                {
                    "form": self.form_class(),
                    "otp_sent": True,
                }
            )

        return render(request, self.template_name, {"form": form}) 


class LogoutView(View):
    @method_decorator(login_required)
    def get(self, request, *args, **kwargs):
        logout(request)
        return redirect('users:login')

    def post(self, request, *args, **kwargs):
        logout(request)
        return redirect('users:login')
