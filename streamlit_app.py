import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from cluster_model import load_data, predict, relative_scores

st.set_page_config(page_title='Retail Location Intelligence | Kelompok 7',page_icon='📊',layout='wide')
@st.cache_data
def data(): return load_data()
cities, model = data()
colors={'C0':'#168B55','C1':'#2563EB','C2':'#D38A21'}
names={0:'Priority Expansion',1:'Selective Expansion',2:'Strategic Expansion'}
cities['Cluster_Label']='C'+cities.Cluster.astype(str)
labels={'Larceny_Theft_Rate':'Larceny-Theft Rate','Burglary_Rate':'Burglary Rate','Robbery_Rate':'Robbery Rate','Aggravated_Assault_Rate':'Aggravated Assault Rate','Motor_Vehicle_Theft_Rate':'Motor Vehicle Theft Rate','Census_Population':'Census Population','Population_Growth_Rate':'Population Growth (%)','Median_Household_Income':'Median Household Income (USD)'}
st.markdown('''<style>.hero{background:#102b3f;color:white;padding:24px 28px;border-radius:14px;margin-bottom:22px}.hero h1{color:white;font-size:2rem;margin:0}.hero p{color:#c5d9e5;margin:8px 0 0}.stMetric{border:1px solid #dce5e9;border-radius:12px;padding:12px} </style><div class="hero"><small>KELOMPOK 7 · DATA ANALYSIS · 2025 SNAPSHOT</small><h1>Retail Location Intelligence</h1><p>Crime risk &amp; market opportunity | K-Means Balanced</p></div>''',unsafe_allow_html=True)
page=st.sidebar.radio('Navigasi',['Overview','Cluster Profiles','City Explorer','Cluster Simulation','Methodology'])
st.sidebar.caption('Model tetap · 7.173 kota · K = 3')
st.sidebar.info('Alat screening awal, bukan keputusan investasi atau jaminan keamanan.')

def matrix(df):
    fig=px.scatter(df,x='Risk_Score',y='Opportunity_Score',color='Cluster_Label',color_discrete_map=colors,category_orders={'Cluster_Label':['C0','C1','C2']},hover_name='City',hover_data=['State','Census_Population','Selected_Crime_Rate'],opacity=.55,labels={'Risk_Score':'Risk Score','Opportunity_Score':'Opportunity Score','Cluster_Label':'Cluster'})
    fig.update_traces(marker={'size':6})
    fig.add_vline(x=model['risk_cut'],line_dash='dash',line_color='gray');fig.add_hline(y=model['opportunity_cut'],line_dash='dash',line_color='gray')
    for c in model['clusters']:
        fig.add_trace(go.Scatter(x=[c['risk']],y=[c['opportunity']],mode='markers+text',text=[f"C{c['id']} median"],textposition='top center',marker={'symbol':'diamond','size':13,'color':colors[f"C{c['id']}"],'line':{'color':'black','width':1}},showlegend=False))
    fig.update_layout(height=520,xaxis_range=[0,100],yaxis_range=[0,100],legend_title='Cluster',margin=dict(l=10,r=10,t=25,b=10))
    st.plotly_chart(fig,use_container_width=True)
    st.caption('Garis putus-putus: median skor seluruh kandidat. Kuadran individual tidak sama dengan keanggotaan K-Means.')

if page=='Overview':
    a,b,c,d=st.columns(4)
    a.metric('Kota',f'{len(cities):,}');b.metric('Cluster','3');c.metric('Silhouette',f"{model['metrics']['Silhouette']:.4f}");d.metric('Priority Expansion','332')
    st.subheader('Distribusi cluster')
    counts=cities.groupby('Cluster_Label').size().reset_index(name='Kota')
    fig=px.bar(counts,x='Kota',y='Cluster_Label',orientation='h',color='Cluster_Label',color_discrete_map=colors,text='Kota');fig.update_layout(showlegend=False,height=250,margin=dict(t=10,b=10));st.plotly_chart(fig,use_container_width=True)
    st.subheader('Risk–Opportunity Matrix');matrix(cities)
    st.caption('Sumber: data hasil Clustering Kelompok 7. Sebanyak 332 anggota C0 bukan shortlist akhir 83 kota dari integrasi seluruh metode.')
elif page=='Cluster Profiles':
    st.subheader('Profil tiga cluster')
    for col,c in zip(st.columns(3),model['clusters']):
        with col:
            st.markdown(f"### :{'green' if c['id']==0 else 'blue' if c['id']==1 else 'orange'}[C{c['id']}] — {c['recommendation']}")
            st.metric('Jumlah kota',f"{c['count']:,}");st.metric('Median Risk Score',f"{c['risk']:.2f}");st.metric('Median Opportunity Score',f"{c['opportunity']:.2f}")
            st.write(f"Median populasi: {c['medians']['Census_Population']:,.0f}")
            st.write(f"Median pertumbuhan: {c['medians']['Population_Growth_Rate']:.2f}%")
            st.write(f"Median pendapatan: ${c['medians']['Median_Household_Income']:,.0f}")
            st.write(['Pasar menarik; tetap periksa risiko individual.','Risiko relatif rendah; ukuran pasar terbatas.','Peluang relatif menarik; perlu mitigasi risiko.'][c['id']])
    prof=pd.DataFrame({f"C{c['id']}":c['medians'] for c in model['clusters']}).rename(index=labels)
    st.dataframe(prof.style.format('{:,.2f}'),use_container_width=True)
    matrix(cities)
elif page=='City Explorer':
    st.subheader('Cari dan bandingkan kota')
    a,b,c=st.columns(3); query=a.text_input('Nama kota'); states=b.multiselect('State',sorted(cities.State.unique())); clusters=c.multiselect('Cluster',list(colors),default=list(colors))
    filtered=cities[cities.Cluster_Label.isin(clusters)]
    if query: filtered=filtered[filtered.City.str.contains(query,case=False,regex=False,na=False)]
    if states: filtered=filtered[filtered.State.isin(states)]
    sort=st.selectbox('Urutkan',['Opportunity_Score','Risk_Score','City','Census_Population']); filtered=filtered.sort_values(sort,ascending=sort=='City')
    st.write(f'{len(filtered):,} kota ditemukan')
    fields=['City','State','Cluster_Label','Risk_Score','Opportunity_Score','Census_Population','Median_Household_Income','Selected_Crime_Rate']
    st.dataframe(filtered[fields],hide_index=True,use_container_width=True,column_config={k:st.column_config.NumberColumn(format='%.2f') for k in ['Risk_Score','Opportunity_Score','Selected_Crime_Rate']})
    st.download_button('Unduh hasil filter CSV',filtered.drop(columns='Cluster_Label').to_csv(index=False),'filtered_cities.csv','text/csv')
    if not filtered.empty:
        lookup=filtered.set_index('Place_FIPS'); key=st.selectbox('Detail kota',lookup.index,format_func=lambda k:f"{lookup.loc[k,'City']}, {lookup.loc[k,'State']}"); row=lookup.loc[key]
        st.markdown(f"### {row.City}, {row.State} — C{row.Cluster}")
        a,b,c=st.columns(3);a.metric('Risk Score',f'{row.Risk_Score:.2f}');b.metric('Opportunity Score',f'{row.Opportunity_Score:.2f}');c.metric('Selected Crime Rate',f'{row.Selected_Crime_Rate:,.2f}')
        st.dataframe(pd.DataFrame({'Indikator':[labels[f] for f in model['features']],'Nilai':[row[f] for f in model['features']]}),hide_index=True,use_container_width=True)
        if row.Small_Population_Flag: st.warning('Populasi kecil: crime rate sensitif terhadap perubahan jumlah kasus.')
        if row.Income_High_MOE_Review: st.warning('Estimasi pendapatan memiliki margin of error yang perlu ditinjau.')
elif page=='Cluster Simulation':
    st.subheader('Simulasi cluster untuk input baru')
    st.caption('Gunakan lima crime rate per 100.000 penduduk FBI, populasi Census, pertumbuhan tahunan dalam persen, dan pendapatan USD.')
    key=st.selectbox('Pilih kota sebagai contoh input',cities.index,format_func=lambda k:f"{cities.loc[k,'City']}, {cities.loc[k,'State']}")
    row=cities.loc[key]
    with st.form('simulation'):
        cols=st.columns(2); values={}
        for i,f in enumerate(model['features']):
            values[f]=cols[i%2].number_input(labels[f],min_value=-100.0 if f=='Population_Growth_Rate' else (1.0 if f=='Census_Population' else 0.0),value=float(row[f]),format='%.6f',key=f'{key}_{f}')
        submit=st.form_submit_button('Tentukan cluster',type='primary')
    if submit:
        try:
            k,dist=predict(values,model);rs,os=relative_scores(values,cities,model)
            st.success(f'C{k} — {names[k]}');a,b,c=st.columns(3);a.metric('Cluster',f'C{k}');b.metric('Risk Score (estimasi)',f'{rs:.2f}');c.metric('Opportunity Score (estimasi)',f'{os:.2f}')
            st.dataframe(pd.DataFrame({'Centroid':['C0','C1','C2'],'Jarak':dist}),hide_index=True)
            st.caption('Skor simulasi menggunakan empirical midrank terhadap referensi tetap; dapat sedikit berbeda dari percentile asli kota. Cluster ditentukan oleh jarak centroid, bukan kedua skor tersebut.')
        except ValueError as e: st.error(str(e))
else:
    st.subheader('Metodologi dan evaluasi')
    st.write('Model terpilih: K-Means Balanced K=3. Log1p pada tujuh fitur nonnegatif, RobustScaler, bobot risiko 50% dan peluang 50%, kemudian jarak Euclidean ke centroid tetap.')
    st.latex(r'd(x,c)=\sqrt{\sum_j w_j(z_j-c_j)^2}')
    st.caption('Centroid yang disimpan sudah berada dalam ruang fitur berbobot.')
    st.dataframe(pd.DataFrame(model['comparison']),hide_index=True,use_container_width=True)
    st.write('DBSCAN memiliki silhouette lebih tinggi pada titik non-noise, tetapi cluster terkecil tidak memenuhi batas minimum 1%. K-Means Balanced dipilih untuk keseimbangan dimensi bisnis, bukan karena silhouette tertinggi.')
    st.warning('Model direkonstruksi dari data preparation dan parameter notebook. Batas yurisdiksi serta kelengkapan pelaporan FBI belum diverifikasi resmi. Opportunity Score bukan profit, dan Risk Score bukan probabilitas kriminalitas. Aplikasi hanya mencakup clustering.')
