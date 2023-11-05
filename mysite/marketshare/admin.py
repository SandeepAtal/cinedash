from django.contrib import admin
from .models import Cinema, Catchment, Dailydata, Region

# Register your models here.
class CinemaAdmin(admin.ModelAdmin):
    list_display = ("cinema_name","chain","catchment", "no_of_screens", "no_of_seats","city")
    search_fields = ("cinema_name","chain", "catchment__name", "city")


class DailydataAdmin(admin.ModelAdmin):
    list_display = ("cinema","date","admits","atp")

class RegionAdmin(admin.ModelAdmin):
    list_display = ("name","regional_manager")

class CatchmentAdmin(admin.ModelAdmin):
    list_display = ("name","region")

admin.site.register(Cinema, CinemaAdmin)
admin.site.register(Catchment, CatchmentAdmin)
admin.site.register(Dailydata,DailydataAdmin)
admin.site.register(Region, RegionAdmin)