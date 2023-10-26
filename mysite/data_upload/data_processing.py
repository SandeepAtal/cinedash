from io import StringIO
import pandas as pd
import re, glob, math, datetime
from datetime import datetime as dt, timedelta
import numpy as np
from num2words import num2words
import re
from django.contrib.auth.decorators import login_required

def normalize(text):
#    print(text)
    stop_words = ['IMAX','4DX','3D','2D']
    for word in stop_words:
        text = re.sub(word,"",text)
        text = re.sub('[\(\)]',"",text)
    text = re.sub('\s\s',' ',text)  
    text = text.strip()
    new_text = ""
    for t in text:
        if t.isdigit():
            new_text = new_text+num2words(t)
        else:
            new_text = new_text+t
    return new_text.upper()

@login_required()
def data_cgv(request, keys_files, admits_files):
    cgv_keys = pd.DataFrame(columns=['movie_name','city','cinema','audi_type','show_id','start_time','url','date'])

    def get_weeknum(date_string):
        date=dt.strptime(date_string,'%Y-%m-%d')
        date = date-timedelta(days=2)
        weeknum=date.isocalendar().week
        return weeknum

    for file in keys_files:
        df_itmdt = pd.read_csv(StringIO(file.read().decode('utf-8')), delimiter=',|;')
        date=re.findall('(?<=_keys )[0-9]+',file.name)[0]
        date=dt.strptime(date,'%d%m%y')
        date = dt.strftime(date,'%Y-%m-%d')	
        df_itmdt['date']=date
        df_itmdt['Week'] = df_itmdt['date'].apply(lambda x: get_weeknum(x))
        cgv_keys = cgv_keys._append(df_itmdt)

    print(cgv_keys)
    admits_cols=['url','Total Seats','Total Admits','ATP']
    cgv_admits = pd.DataFrame(columns=admits_cols)

    for file in admits_files:
        df_itmdt = pd.read_csv(StringIO(file.read().decode('utf-8')), delimiter=',|;')
        df_itmdt.columns = admits_cols
        cgv_admits = cgv_admits._append(df_itmdt)

    cgv_data = pd.merge(cgv_keys,cgv_admits,how='outer',on='url')
    cgv_data['NAN Admits']=cgv_data['Total Seats'].apply(lambda x:math.isnan(x))
    total_admits_mean = cgv_data['Total Admits'].mean()
    total_seats_mean = cgv_data['Total Seats'].mean()
    cgv_data['Total Admits'].fillna(value=total_admits_mean)
    cgv_data['Total Seats'].fillna(value=total_seats_mean)
    cgv_data['GBOR']=cgv_data['ATP']*cgv_data['Total Admits']
    cgv_data.to_csv('1.csv')
    cgv_data['movie_name'] = cgv_data['movie_name'].apply(lambda x:normalize(x))
    print(cgv_data)

    cgv_summary = pd.pivot_table(cgv_data,index=['Week','cinema','date','movie_name'],values=['Total Admits','GBOR', 'show_id'],aggfunc= {
          'Total Admits':np.sum,
          'GBOR':np.sum,
          'show_id': 'count'
    })

    cgv_summary = cgv_summary.drop(cgv_summary[cgv_summary['Total Admits']==0].index)
    cgv_summary['ATP'] = cgv_summary['GBOR']/cgv_summary['Total Admits']
    cgv_summary = cgv_summary.drop(['GBOR'], axis=1)
    cgv_summary = cgv_summary.reset_index()
    cgv_summary.columns = ['week', 'cinema','date','movie', 'admits','shows','atp']
    print(cgv_summary)
    return cgv_summary


@login_required()
def data_xxi(request, keys_files, admits_files):
    keys_cols = ['Cinema','Cinema Code','Movie','Movie Code','Date','Showtime','Ticket Price','URL','a','b','c']
    xxi_keys = pd.DataFrame(columns=keys_cols)

    for file in keys_files:
        df_itmdt = pd.read_csv(file,names=keys_cols)
        xxi_keys = xxi_keys._append(df_itmdt)

    xxi_keys = xxi_keys.drop(['a','b','c'],axis=1)
    admits_cols=['URL','Scrapped Admits','Remaining Seats','Total Admits']
    xxi_admits = pd.DataFrame(columns=admits_cols)

    for file in admits_files:
        df_itmdt = pd.read_csv(file,names=admits_cols)
        xxi_admits = xxi_admits._append(df_itmdt)

    xxi_data = pd.merge(xxi_keys,xxi_admits,how='outer',on='URL')
    xxi_data['NAN Admits']=xxi_data['Scrapped Admits'].apply(lambda x:math.isnan(x))
    scrapped_admits_mean = xxi_data['Scrapped Admits'].mean()
    remaining_seats_mean = xxi_data['Remaining Seats'].mean()
    total_admits_mean = xxi_data['Total Admits'].mean()
    total_capacity = remaining_seats_mean+total_admits_mean
    xxi_data['Scrapped Admits'].fillna(value=scrapped_admits_mean)
    xxi_data['Remaining Seats'].fillna(value=remaining_seats_mean)
    xxi_data['Total Admits'].fillna(value=total_admits_mean)
    xxi_data['Total Admits']=np.where((xxi_data['Remaining Seats']==0),total_capacity,xxi_data['Total Admits'])
    xxi_data['GBOR']=xxi_data['Ticket Price']*xxi_data['Total Admits']
    xxi_data=xxi_data.drop(['Cinema Code','Movie Code','Ticket Price'],axis=1 )
    xxi_data['Movie'] = xxi_data['Movie'].apply(lambda x: normalize(x))

    def get_weeknum(date_string):
        date=dt.strptime(date_string,'%d-%m-%Y')
        date = date-timedelta(days=2)
        weeknum=date.isocalendar().week
        return weeknum

    weeknum = get_weeknum(xxi_data['Date'][0])
    xxi_data['Week Number']=weeknum

    def change_dateformat(date):
          date = dt.strptime(date,'%d-%m-%Y')
          new_date = dt.strftime(date,'%Y-%m-%d')
          return new_date

    xxi_summary = pd.pivot_table(xxi_data,index=['Week Number','Cinema','Date','Movie'],values=['Total Admits','GBOR', 'URL'],aggfunc= 
                                 {
                                       'Total Admits':np.sum,
                                       'GBOR':np.sum,
                                       'URL':'count'
                                 })

    print(xxi_summary)
    xxi_summary = xxi_summary.drop(xxi_summary[xxi_summary['Total Admits']==0].index)
    xxi_summary['ATP'] = xxi_summary['GBOR']/xxi_summary['Total Admits']
    xxi_summary = xxi_summary.reset_index()
    xxi_summary['Date'] = xxi_summary['Date'].apply(lambda x:change_dateformat(x))
    xxi_summary = xxi_summary.drop(['GBOR'], axis=1)
    xxi_summary.columns = ['week', 'cinema','date','movie', 'admits','shows','atp']
    print(xxi_summary)
    return xxi_summary


@login_required()
def cnpl_data(request, cpl_files):
    cpl_data = pd.DataFrame(columns =['BusinessPeriod', 'Date', 'CinemaSite', 'Film', 'Admits', 'HO Box Office Gross', 'Number of Sessions'])
    for file in cpl_files:
        df_itmdt = pd.read_excel(file,sheet_name='cpl-data',usecols='A:G')
        df_itmdt = df_itmdt.fillna(method='ffill')
        cpl_data = cpl_data._append(df_itmdt)
    cpl_data = cpl_data.drop('BusinessPeriod',axis=1)	
    def get_weeknum(date):
        date=dt.strptime(date,'%Y-%m-%d')
        date = date-timedelta(days=2)
        weeknum=date.isocalendar().week
        return weeknum
    print(cpl_data)	
    cpl_data['week'] = cpl_data['Date'].apply(lambda x:get_weeknum(x))
    cpl_data.columns = ['date','cinema','movie','admits','gbor','shows','week']
    cpl_data['admits'] = cpl_data['admits'].apply(lambda x: np.nan if x == 0 else x)
    cpl_data['atp'] = cpl_data['gbor']/cpl_data['admits']
    cpl_data = cpl_data.drop('gbor',axis=1)
    cpl_data['movie'] = cpl_data['movie'].apply(lambda x: normalize(x))
    return cpl_data

def bulk_data(request, bulk_file):
    bulk_df = pd.read_excel(bulk_file,sheet_name='Sheet1',usecols='B:G')
    bulk_df = bulk_df.fillna(method='ffill')
    def get_weeknum(date):
        date=dt.strptime(date,'%Y-%m-%d')
        date = date-timedelta(days=2)
        weeknum=date.isocalendar().week
        return weeknum
    bulk_df['week'] = bulk_df['Date'].apply(lambda x: get_weeknum(x))
    bulk_df['movie'] = 'All'
    bulk_df.columns = ['cinema','date','admits','shows','atp','gbor','week']
    bulk_df['admits'] = bulk_df['admits'].apply(lambda x: np.nan if x == 0 else x)
    bulk_df = bulk_df.drop('gbor',axis=1)
    bulk_df['movie'] = bulk_df['movie'].apply(lambda x: normalize(x))
    return bulk_df
