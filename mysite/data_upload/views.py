# import pandas as pd
# import fnmatch
# from io import StringIO
# from django.shortcuts import render
# from .forms import UploadFileForm
# from django.http import HttpResponseRedirect
# from .data_processing import data_cgv, data_xxi, cnpl_data
# from marketshare.models import Cinema, Dailydata
# from datetime import datetime as dt, timedelta
# from django.contrib.auth.decorators import login_required, user_passes_test

# @user_passes_test(lambda u: u.is_superuser)
# def missing_data(request):
#     sdate = '2022-01-01'
#     edate = dt.today()
#     range = pd.date_range(sdate,edate-timedelta(days=1),freq='d')
#     data = pd.DataFrame(list(Dailydata.objects.all().values()))
#     data = data[['cinema_id','date']]
#     data = data.dropna(axis=0)
#     cinemas = pd.DataFrame(list(Cinema.objects.all().values('id','chain')))
#     cinemas.columns = ['cinema_id','chain']
#     data = data.merge(cinemas,how='outer',on='cinema_id')
#     data = data.pivot_table(index='date',columns='chain')
#     df = pd.DataFrame(range, columns=['date'])
#     data.reset_index(inplace=True)
#     column_list = [x[0] if x[1] =='' else x[1] for x in data.columns]
#     data.columns = column_list
#     df['date'] = df['date'].apply(lambda x:dt.strftime(x,'%Y-%m-%d'))
#     data['date'] = data['date'].apply(lambda x:dt.strftime(x,'%Y-%m-%d'))
#     data = data.merge(df,how='right',on='date')
#     data=data[data.isna().any(axis=1)]
#     print(data)
#     df_html = data.to_html(classes = 'my_class" id = "my_id')
#     return df_html

# @user_passes_test(lambda u: u.is_superuser)
# def upload_file(request):
#     if request.method == 'POST':
#         form = UploadFileForm(request.POST, request.FILES)
#         if form.is_valid():
#             return HttpResponseRedirect('success.html')
#     else:
#         form = UploadFileForm()

#     df_html = missing_data(request)
#     return render(request, 'data_upload/upload.html', {'form': form, 'df_html':df_html})

# @user_passes_test(lambda u: u.is_superuser)
# def create_dailydata(request,df):
#     df.fillna(0, inplace=True)
#     df['cinema'] = df['cinema'].str.upper()
#     df['cinema']=df['cinema'].apply(lambda x:Cinema.objects.filter(cinema_name=x).first())
#     print(df)
#     dailydata = [
#         Dailydata(
#             cinema = row['cinema'],
#             date = row['date'],
#             admits = row['admits'],
#             shows = row['shows'],
#             atp = row['atp'],
#             movie = row['movie']
#         )
#         for i, row in df.iterrows()
#     ]
#     Dailydata.objects.bulk_create(dailydata)

# @user_passes_test(lambda u: u.is_superuser)
# def success_cgv(request):
#     df = pd.DataFrame()
#     keys_files = []
#     admits_files = []
#     for file in request.FILES.getlist('file_field'):
#         print(file.name)
#         if fnmatch.fnmatch(file.name,'cgv_keys*'):
#             keys_files.append(file)
#         if fnmatch.fnmatch(file.name,'cgv_admits*'):
#             admits_files.append(file)
#     print(admits_files, keys_files)
#     df_week = data_cgv(request, keys_files,admits_files)
#     create_dailydata(request,df_week)
#     return render(request,'data_upload/success.html',{'df_html':file})

# @user_passes_test(lambda u: u.is_superuser)
# def success_xxi(request):
#     df = pd.DataFrame()
#     keys_files = []
#     admits_files = []
#     for file in request.FILES.getlist('file_field'):
#         print(file.name)
#         if fnmatch.fnmatch(file.name,'xxi_keys*'):
#             keys_files.append(file)
#         if fnmatch.fnmatch(file.name,'xxi_admits*'):
#             admits_files.append(file)
#     print(admits_files, keys_files)
#     df_week = data_xxi(request, keys_files,admits_files)
#     create_dailydata(request,df_week)
#     return render(request,'data_upload/success.html',{'df_html':file})

# @user_passes_test(lambda u: u.is_superuser)
# # Create your views here.
# def success_cnpl(request):
#     df = pd.DataFrame()
#     cnpl_files = []
#     for file in request.FILES.getlist('file_field'):
#         print(file.name)
#         cnpl_files.append(file)
#     print(cnpl_files)
#     df_week = cnpl_data(request, cnpl_files)
#     create_dailydata(request,df_week)
#     return render(request,'data_upload/success.html',{'df_html':file})