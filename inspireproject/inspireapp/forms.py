from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser, Course, Batch, Material, Video, Task, Submission

class RegisterForm(UserCreationForm):
    role = forms.ChoiceField(choices=[('ADMIN','Admin'),('TRAINER','Trainer'),('STUDENT','Student')])
    class Meta:
        model = CustomUser
        fields = ('username','email','role','password1','password2')

class LoginForm(AuthenticationForm):
    pass

class TrainerForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('username','email','first_name','last_name')

class StudentForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('username','email','first_name','last_name')

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ('name','description')

class BatchForm(forms.ModelForm):
    class Meta:
        model = Batch
        fields = ('name','course','trainer','start_time','end_time')

class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ('title','file','course','batch')

class VideoForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ('title','url','course','batch')

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ('title','description','course','batch','due_date')

class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ('answer_text','file')