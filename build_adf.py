"""Emit an ARM template for an existing Azure Data Factory with preconfigured linked services."""
from generate import ROOT,COUNTS,fields
import json

def expr(value):
    return {'type':'Expression','value':value}

def resources():
    items=[]
    def add(kind,name,props,deps=()):
        items.append(dict(type='Microsoft.DataFactory/factories/'+kind,
             name="[concat(parameters('factoryName'), '/"+name+"')]",
             apiVersion='2018-06-01',properties=props,
             dependsOn=["[resourceId('Microsoft.DataFactory/factories/"+k+"', parameters('factoryName'), '"+n+"')]" for k,n in deps]))
    def linked(param):
        return dict(type='LinkedServiceReference',referenceName="[parameters('"+param+"')]")
    csvds='LCC_ValidatedCSV'
    sqlds='LCC_SQLTable'
    add('datasets',csvds,dict(linkedServiceName=linked('lakeService'),type='DelimitedText',
        parameters={'folder':{'type':'String'},'file':{'type':'String'}},
        typeProperties=dict(location=dict(type='AzureBlobFSLocation',fileSystem="[parameters('fileSystem')]",
        folderPath=expr('@dataset().folder'),fileName=expr('@dataset().file')),
        columnDelimiter=',',firstRowAsHeader=True,quoteChar='"',escapeChar='"',encodingName='UTF-8')))
    add('datasets',sqlds,dict(linkedServiceName=linked('sqlService'),type='AzureSqlTable',
        parameters={'table':{'type':'String'}},typeProperties={'schema':'dbo','table':expr('@dataset().table')}))
    chain=[]
    for table in COUNTS:
        mappings=[{'source':{'name':col},'sink':{'name':col}} for col in fields(table)]
        chain.append(dict(name='Load_'+table,type='Copy',
          dependsOn=[dict(activity=chain[-1]['name'],dependencyConditions=['Succeeded'])] if chain else [],
          policy=dict(timeout='0.01:00:00',retry=2,retryIntervalInSeconds=30),
          inputs=[dict(type='DatasetReference',referenceName=csvds,parameters={'folder':expr('@pipeline().parameters.folder'),'file':table+'.csv'})],
          outputs=[dict(type='DatasetReference',referenceName=sqlds,parameters={'table':table})],
          typeProperties=dict(source=dict(type='DelimitedTextSource',storeSettings=dict(type='AzureBlobFSReadSettings',recursive=False)),
          sink=dict(type='AzureSqlSink',writeBehavior='upsert',upsertSettings=dict(useTempDB=True,keys=['id'])),
          translator=dict(type='TabularTranslator',mappings=mappings,typeConversion=True,typeConversionSettings=dict(allowDataTruncation=False)))))
    add('pipelines','LCC_Publish',dict(parameters={'folder':{'type':'String'}},concurrency=1,activities=chain),[('datasets',csvds),('datasets',sqlds)])
    return items

if __name__=='__main__':
    doc={'$schema':'https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#',
         'contentVersion':'1.0.0.0','parameters':{k:{'type':'string'} for k in ('factoryName','lakeService','sqlService','fileSystem')},'resources':resources()}
    (ROOT/'adf/template.json').write_text(json.dumps(doc,indent=2)+'\n',encoding='utf-8')
