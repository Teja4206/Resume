from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.template import loader
from django.core.mail import send_mail
from django.conf import settings
from app.models import Profile
import pdfkit

# Accept form submission and send email
def accept(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("mobile")
        about = request.POST.get("about")
        degree = request.POST.get("degree")
        university = request.POST.get("university")
        school = request.POST.get("school")
        previous_work = request.POST.get("previous_work")
        skills = request.POST.get("skills")

        # Save to database
        profile = Profile(
            name=name, email=email, phone=phone, summary=about,
            degree=degree, university=university, school=school,
            previous_work=previous_work, skills=skills
        )
        profile.save()

        # ✅ Send confirmation email
        try:
            subject = 'Resume Submitted Successfully'
            message = f"Hi {name},\n\nYour resume has been submitted successfully.\n\nThanks!"
            from_email = settings.EMAIL_HOST_USER
            recipient_list = [email]

            send_mail(subject, message, from_email, recipient_list)
            print("✅ Email sent successfully")
        except Exception as e:
            print("❌ Email failed:", e)

        # Redirect to success page
        return redirect(f'/success/?name={name}')
    
    return render(request, 'app/accept.html')


# Generate PDF from resume template
def resume(request, id):
    user_profile = Profile.objects.get(id=id)
    template = loader.get_template('app/resume.html')
    html = template.render({'user_profile': user_profile})
    options = {
        'page-size': 'A4',
        'encoding': 'UTF-8',
    }
    pdf = pdfkit.from_string(html, False, options=options)
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="resume.pdf"'
    return response


# List all submitted profiles
def list(request):
    profiles = Profile.objects.all()
    return render(request, 'app/list.html', {'profiles': profiles})


# Success page
def success(request):
    name = request.GET.get("name", "User")
    return render(request, 'app/success.html', {'name': name})
