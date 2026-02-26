from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Course
from .models import Enrollment
from .forms import CourseForm


def is_teacher(user):
    return user.is_staff 


def course_list(request):
    courses = Course.objects.all()
    return render(request, 'courses/course_list.html', {'courses': courses})


def course_detail(request, id):
    course = get_object_or_404(Course, id=id)

    is_enrolled = False

    if request.user.is_authenticated and not request.user.is_staff:
        is_enrolled = Enrollment.objects.filter(
            student=request.user,
            course=course
        ).exists()

    context = {
        'course': course,
        'is_enrolled': is_enrolled
    }

    return render(request, 'courses/course_detail.html', context)

@login_required
def enroll_course(request, id):
    course = get_object_or_404(Course, id=id)

    if request.user.is_staff:
        messages.error(request, "Адміністратор не може записуватись на курси.")
        return redirect('course_detail', id=id)

    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user,
        course=course
    )

    if created:
        messages.success(request, "Ви успішно записались на курс!")
    else:
        messages.info(request, "Ви вже записані на цей курс.")

    return redirect('course_detail', id=id)


@login_required
@user_passes_test(is_teacher)
def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('course_list')
    else:
        form = CourseForm()
    return render(request, 'courses/course_form.html', {'form': form, 'title': 'Створити курс'})


@login_required
@user_passes_test(is_teacher)
def course_update(request, id):
    course = get_object_or_404(Course, id=id)
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect('course_detail', id=course.id)
    else:
        form = CourseForm(instance=course)
    return render(request, 'courses/course_form.html', {'form': form, 'title': 'Редагувати курс'})


@login_required
@user_passes_test(is_teacher)
def course_delete(request, id):
    course = get_object_or_404(Course, id=id)
    if request.method == 'POST':
        course.delete()
        return redirect('course_list')
    return render(request, 'courses/course_confirm_delete.html', {'course': course})