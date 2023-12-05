import pandas as pd
from datetime import datetime as dt1, timedelta
import re
import numpy as np
from .models import Catchment, Region, Cinema, Dailydata
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import date as dt
from django.contrib.auth.decorators import login_required

df_format = pd.DataFrame(data = [
                ['XXI', 'XXI-1', 'rgb(255,192,0)','rgb(0,0,0)'],
                ['XXI', 'XXI-2', 'rgb(168,128,0)','rgb(0,0,0)'],
                ['XXI', 'XXI-3', 'rgb(255,255,0)','rgb(0,0,0)'],
                ['XXI', 'XXI-4', 'rgb(228,108,10)','rgb(0,0,0)'],
                ['CGV', 'CGV-1', 'rgb(192,0,0)','rgb(255,255,255)'],
                ['CGV', 'CGV-2', 'rgb(255,0,0)','rgb(255,255,255)'],
                ['CGV', 'CGV-3', 'rgb(235,35,221)'],
                ['CGV', 'CGV-4', 'rgb(139,29,87)'],
                ['CPL', 'CPL-1', 'rgb(0,0,102)','rgb(255,255,255)']],
                columns = ['Cinema Chain','Line Id','line_color', 'text_color']
                )

@login_required()
def create_df(request, catchment, period):
    catchment = Catchment.objects.filter(name=catchment).first().id
    cinemas = Cinema.objects.filter(catchment = catchment)
    cn = list(cinemas)
    data = Dailydata.objects.filter(cinema__in=cn).values()
    df = pd.DataFrame(list(data))
    df['year'] = df['date'].apply(lambda x: x.year) 
    df['gbor'] = df['admits']*df['atp']
    df = df[df['year']>2021]
    if period == 'weekly':
        df['week'] = df['date'].apply(lambda x:(x+timedelta(days=3)).isocalendar()[1])
        df_admits = df.pivot_table(index=['year','week'],columns='cinema_id',values='admits',aggfunc=np.sum)
        df_rev = df.pivot_table(index=['year','week'],columns='cinema_id',values='gbor',aggfunc=np.sum)
    if period == 'monthly':
        df['month']=df['date'].apply(lambda x: x.month)
        df_admits = df.pivot_table(index=['year','month'],columns='cinema_id',values='admits',aggfunc=np.sum)
        df_rev = df.pivot_table(index=['year','month'],columns='cinema_id',values='gbor',aggfunc=np.sum)
    if period == 'yearly':
        df_admits = df.pivot_table(index=['year'],columns='cinema_id',values='admits',aggfunc=np.sum)
        df_rev = df.pivot_table(index=['year'],columns='cinema_id',values='gbor',aggfunc=np.sum)   
#    df['year']=df['date'].apply(lambda x:(x+timedelta(days=3)).isocalendar()[0])
    df_admits['total'] = df_admits.sum(axis=1)
    df_rev['total'] = df_rev.sum(axis=1)
    df_atp = df_rev/df_admits
    df_edge = pd.DataFrame()
    for column in list(df_admits.columns)[:-1]:
        df_admits[column] = df_admits[column]/df_admits['total']
        df_rev[column] = df_rev[column]/df_rev['total']
        df_edge[column]=df_atp[column]/df_atp['total']
    return [df_admits,df_rev, df_atp, df_edge]

def get_date(row):
    year = row['year'].astype(int)
    week = row['week'].astype(int)
    month_date = dt.fromisocalendar(year, week,3)
    return month_date

def get_month_date(row):
    year = str(row['year'].astype(int))
    month = str(row['month'].astype(int))
    datestr = year+month
    date = dt1.strptime(datestr, '%Y%m').date()
    return date

@login_required()
def graph_data(request,df,chart_name,tickformat,period,adm=bool):
    df.reset_index(inplace=True)
    if period == 'weekly':  
        df.sort_values(['year','week'],inplace=True)
        df['week'] = df.apply(lambda x: get_date(x), axis=1)
        chain_list = ['year', 'week','total']
        cinema_list = ['year', 'week','total']
        x_values=list(df['week'])
    if period == 'monthly':
        df.sort_values(['year','month'],inplace=True)
        df['month'] = df.apply(lambda x: get_month_date(x), axis=1)
        chain_list = ['year', 'month','total']
        cinema_list = ['year', 'month','total'] 
        x_values=list(df['month'])
    if period == 'yearly':
        df.sort_values(['year'],inplace=True)
        chain_list = ['year','placeholder','total']
        cinema_list = ['year','placeholder','total']
        df.insert(loc=1, column = 'placeholder',value=1)
        x_values=list(df['year'])
    cpl_cinema = ""
    xxi_counter = 1
    cgv_counter = 1
    for column in list(df.columns)[2:]:
        if column == 'total':
            pass
        else:
            chain = Cinema.objects.filter(id=column).first().chain
            if chain == 'XXI':
                chain_list.append(chain+'-'+str(xxi_counter))
                xxi_counter = xxi_counter+1
                cinema_list.append(column)
            elif chain == 'CGV':
                chain_list.append(chain+'-'+str(cgv_counter))
                cgv_counter = cgv_counter+1
                cinema_list.append(column)
            elif chain == 'CPL':
                cpl_cinema = column
    #print(df.head(73))
    chain_list.append('CPL-1')
    cinema_list.append(cpl_cinema)
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    df = df[cinema_list]
    for i in range(len(chain_list[2:])):
        if list(df.columns)[2+i] == 'total':
            if adm == True:
                name= 'Market Admits'
                fig.add_trace(go.Scatter(x=x_values, y=list(df['total']),mode='lines',name=name, line=dict(color='black', width=1.5)), secondary_y=True)
            else:
                pass
        else:
            id_no= list(df.columns)[2+i]
            cinema_name = Cinema.objects.filter(id=id_no).first().cinema_name
            line_id = chain_list[2+i]
            color=df_format[df_format['Line Id']==line_id]['line_color'].iloc[0]
            fig.add_trace(go.Scatter(x=x_values, y=list(df[id_no]),mode='lines',name=cinema_name, line=dict(color=color,width=3)), secondary_y=False)
    fig.update_layout(
        title_font_family="Tahoma",
        font_family="Tahoma",
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor="white",
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        height=235,
        title={
            'text':"<b>"+chart_name+"</b>",
            'y':0.96,
            'x':0.5,
            'xanchor':'center',
            'yanchor':'top',
            'font':{
                'family':"Tahoma",
                'size':20,
                'color':"black"
            },
        }
        )
    fig.update_yaxes(linewidth=2, linecolor='black',tickformat=tickformat, secondary_y=False, mirror=True,ticks='outside',showline=True, showgrid=True, gridcolor='black')
    if adm == True:
        fig.update_yaxes(linewidth=2, linecolor='black',title='<b>Market Admits</b>', secondary_y=True,mirror=True,ticks='outside',showline=True)
    fig.update_xaxes(showline=True, linewidth=2, linecolor='black')
    html = fig.to_html(default_height='100%', default_width='100%')
    return html


def graph_data_adm(request,catchment, period):
    df = create_df(request, catchment,period)[0]
    html = graph_data(request, df,'Admits Share',".0%", period,True)
    return html

def graph_data_rev(request,catchment, period):
    df = create_df(request,catchment, period)[1]
    html = graph_data(request,df,'Revenue Share',".0%",period,False)
    return html

def graph_data_atp(request,catchment, period):
    df = create_df(request,catchment, period)[2]
    html = graph_data(request,df,'ATP',"",period,False)
    return html

def graph_data_edge(request,catchment, period):
    df = create_df(request,catchment, period)[3]
    df['total']=1
    html = graph_data(request,df,'ATP Edge',".0%",period,False)
    return html

def share(row,column):
    share = row[column]/row['total']
    value = row[column]
    string = str(value)+'/'+"{:.0%}".format(share)
    return string

def get_cinema(id):
    c_name = Cinema.objects.filter(id=id).first().cinema_name
    return c_name

@login_required()
def catchment_table(request,catchment):
    catchment_id = Catchment.objects.filter(name=catchment).first().id
    df_cinemas = pd.DataFrame(list(Cinema.objects.all().values()))
    df = df_cinemas[df_cinemas['catchment_id']==catchment_id]
    chain_list = list(df['chain'])
    df = df[['cinema_name','no_of_screens','no_of_seats']]
    df = df.set_index('cinema_name')
    df = df.T
    df['total'] = df.sum(axis=1)
    print(df)
    for column in list(df.columns)[:-1]:
            df[column] = df.apply(lambda x:share(x, column), axis=1)
    df = df[list(df.columns)[:-1]]
    line_list = []
    color_string = '.dataframe '
    color_string_2 = '.movie_comparison'
    movie_string_m = '.movie_comparison'
    diff_string = '.movie_comparison'
    for i in range(len(chain_list)):
        suffix = chain_list[:i].count(chain_list[i])+1
        chain = chain_list[i]+'-'+str(suffix)
        print(chain)
        color = df_format[df_format['Line Id']==chain]['line_color'].iloc[0]
        text_color=df_format[df_format['Line Id']==chain]['text_color'].iloc[0]
        color_string = color_string+'th:nth-of-type('+str(i+2)+') {background: '+color+'; color: '+text_color+'; }'
        color_string_2 = color_string_2+' thead tr:nth-of-type(2) th:nth-of-type('+str(2*i+2)+') {background: rgb(255,255,255); color: rgb(0,0,0); }'+' thead tr:nth-of-type(2) th:nth-of-type('+str(2*i+3)+') {background: rgb(255,255,255); color: rgb(0,0,0); }'
        movie_string_m = movie_string_m+' thead tr:nth-of-type(1) th:nth-of-type('+str(i+2)+') {background: '+color+'; color: '+text_color+';}'
        diff_string = diff_string+ ' thead tr:nth-of-type(2) th:nth-of-type('+str(i+2+2*(len(chain_list)))+') {background: '+color+'; color: '+text_color+';}'
    style = '<style>'+color_string+'.dataframe th, td { text-align: center; border: 1px solid black; }</style>'
    html = style + df.to_html(justify='center')
    movie_string_m = movie_string_m+color_string_2+diff_string
    return {'html':html,'movie_string_m':movie_string_m}
        

def movie_comparison(request,catchment_name, period):
    catchment = Catchment.objects.filter(name=catchment_name).first().id
    cinemas = Cinema.objects.filter(catchment = catchment)
#   df_cinemas = pd.DataFrame(list(Cinema.objects.all().values()))
    cn = list(cinemas)
    no_of_cinemas = len(cn)
    data = Dailydata.objects.filter(cinema__in=cn).values()
    df = pd.DataFrame(list(data))
    df['year'] = df['date'].apply(lambda x: x.year) 
    df['gbor'] = df['admits']*df['atp']
    max_year = max(list(df['year']))
    df = df[df['year']==max_year]
    df['cinema_id'] = df['cinema_id'].apply(lambda x: get_cinema(x))
    if period == 'weekly':
        df['week'] = df['date'].apply(lambda x:(x+timedelta(days=3)).isocalendar()[1])
        max_week = max(list(df['week']))
        df = df[df['week']==max_week]
        print(df)
        df = df.pivot_table(index='movie',columns='cinema_id',values=['admits','shows'],aggfunc=np.sum)
        df.columns = df.columns.swaplevel(0,1)
        df.sort_index(axis=1, level=0, inplace=True)
        df.loc['Total'] = df.sum()
        for i in range(len(df)-1):
            df.iloc[i] = (df.iloc[i]/df.loc['Total'])
        print(df)
    if period == 'monthly':
        df['month'] = df['date'].apply(lambda x: x.month)
        max_month = max(list(df['month']))
        df = df[df['month']==max_month]
        df = df.pivot_table(index='movie',columns='cinema_id',values=['admits','shows'],aggfunc=np.sum)
    if period == 'yearly':
        df = df.pivot_table(index='movie',columns='cinema_id',values=['admits','shows'],aggfunc=np.sum)
#    df_html = df.to_html(classes = 'my_class" id = "my_id')
    df = df.rename_axis(index=None)
    for i in df.columns.get_level_values(0).unique():
        diff = df[(i,'admits')]-df[(i,'shows')] 
        diff = diff.drop('Total') 
        df[('diff',i)]=diff
        diff = diff.apply('{:.1%}'.format)
    column_list = []
    print(df.columns)
    lvl_1 = []
    lvl_2 = []
    cinema_list = list(df['cinema_id'].unique())
    for cinemas in cinema_list:
        lvl_1.append((cinemas.cinema_name,'Adm'))
        lvl_1.append((cinemas.cinema_name,'Shows'))
        lvl_2.append(('Difference','----'))
    for i in lvl_2:
        lvl_1.append(i)
    print(lvl_1)
    df.columns = pd.MultiIndex.from_tuples(lvl_1)
    df = df.fillna('NA')
    print(df)
    df.iloc[:-1] = df.iloc[:-1].applymap('{:.0%}'.format)
    # df.loc['Total'] = df.loc['Total'].apply('{:.0f}'.format)
    print(df)
    movie_string_m = catchment_table(request,catchment_name)['movie_string_m']
    style = '<style>' +movie_string_m+'.movie_comparison th, td { text-align: center; border: 1px solid black; font-size:12px } .movie_comparison {table-layout: fixed ; width: 100%;} </style>'
    html_updated = re.sub("class=\"dataframe ", "class=\"", df.to_html(classes='movie_comparison'))
    #print(html_updated)
    movie_html = style + html_updated
    return movie_html