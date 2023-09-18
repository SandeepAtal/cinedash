from django.db import models

# Create your models here.
class Catchment(models.Model):
    name = models.CharField(max_length=200)
    region = models.ForeignKey('Region', null=True, on_delete=models.CASCADE)

    def __str__(self):
        return self.name

class Cinema(models.Model):
    cinema_name = models.CharField(max_length=300)
    no_of_screens = models.IntegerField(default=0)
    city = models.CharField(max_length=200)
    no_of_seats = models.IntegerField(default=0)
    XXI = "XXI"
    CGV = "CGV"
    CINEPOLIS = "CPL"
    chain_choices = [
        (XXI, "XXI"),
        (CGV, "CGV"),
        (CINEPOLIS, "CPL"),
    ]
    chain = models.CharField(
        max_length=3,
        choices=chain_choices,
    )
    cinepolis_catchment = models.BooleanField()
    catchment = models.ForeignKey('Catchment', default=300, on_delete=models.CASCADE)

    def __str__(self):
        return self.cinema_name
    
class Dailydata(models.Model):
    cinema = models.ForeignKey('Cinema',on_delete=models.CASCADE,null=True, blank=True)
    date = models.DateField()
    admits = models.IntegerField()
    shows = models.IntegerField()
    atp = models.FloatField()
    gbor = models.FloatField(null=True, blank=True)
    movie = models.CharField(default='All', max_length=300)

    @property
    def get_gbor(self):
        return self.atp*self.admits
    
    def save(self, *args, **kwargs):
        self.gbor = self.get_gbor
        super(Dailydata, self).save(*args, **kwargs)


class Region(models.Model):
    name = models.CharField(max_length=200)
    regional_manager = models.CharField(max_length=200)    

    def __str__(self):
        return self.name