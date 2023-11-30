import pandas as pd
from datetime import datetime as dt, timedelta
import numpy as np
from .data_processing import create_df, graph_data_adm, graph_data_rev, graph_data_atp, graph_data_edge, catchment_table, movie_comparison
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from json import dumps
from .models import Catchment, Region, Cinema, Dailydata
import matplotlib.pyplot as plt
from django.contrib.auth.decorators import login_required

plt.switch_backend('agg')



@login_required()
def index(request):
    data_dict = {}
    regions = Region.objects.all()

    for region in regions:
        catchments = Catchment.objects.filter(region=region)
        region_list = []
        for catchment in catchments:
            region_list.append(catchment.name)
        data_dict[region.name]=region_list
    data_json = dumps(data_dict)
    user = request.user
    return render(request, "marketshare/index.html",{'data':data_json, 'user':user})

"""     fig = create_graph()
    buf = io.BytesIO()
    fig.savefig(buf,format='png')
    buf.seek(0)
    string = base64.b64encode(buf.read())
    uri =  dumps(urllib.parse.quote(string))
 """

@login_required()
def show_graph(request):
    catchment = request.GET.get("catchment_slug")
    period = request.GET.get('period_slug')
    adm_html = graph_data_adm(request,catchment, period)
    adm_html = dumps(adm_html)
    rev_html = graph_data_rev(request,catchment, period)
    rev_html = dumps(rev_html)    
    atp_html = graph_data_atp(request,catchment, period)
    atp_html = dumps(atp_html)     
    edge_html = graph_data_edge(request,catchment, period)
    edge_html = dumps(edge_html)
    table_html = catchment_table(request,catchment)['html']
    table_html = dumps(table_html) 
    movie_html = movie_comparison(request,catchment, period)
    movie_html = dumps(movie_html)  
    return JsonResponse({ 
        'atp_html':atp_html,
        'adm_html':adm_html,
        'rev_html':rev_html,
        'edge_html':edge_html,
        'table_html':table_html,
        'movie_html':movie_html,
        },status=200)
    
