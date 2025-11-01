from django.contrib import admin
from .models import Task

class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'description', 'is_done', 'deadline', 'created_at')
    list_editable = ('is_done',)
    list_filter = ('is_done', 'user')
    search_fields = ('title', 'description')
    date_hierarchy = 'created_at'
    
admin.site.register(Task, TaskAdmin)


