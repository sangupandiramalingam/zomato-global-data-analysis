"""Regenerate the offline Power BI project from the reviewed extract."""
import base64
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'powerbi'
BASE = 'https://developer.microsoft.com/json-schemas/fabric/'
REPORT = 'Zomato.Report'
MODEL = 'Zomato.SemanticModel'
PAGE = 'ad38f6b2ac3ce7825301'
COLUMNS = dict(Outlet='int64', Country='string', City='string', Cuisine='string',
               Rating='double', Delivery='int64', Tier='int64', Cost='int64', Votes='int64')
MEASURES = {
    'Outlets': ('COUNTROWS(Listings)', '#,0'),
    'Rated outlets': ('COUNT(Listings[Rating])', '#,0'),
    'Mean stars': ('AVERAGE(Listings[Rating])', '0.00'),
    'Online delivery': ('DIVIDE(SUM(Listings[Delivery]), [Outlets])', '0.0%'),
    'Mean cost for two': ('IF(HASONEVALUE(Listings[Country]), AVERAGE(Listings[Cost]), BLANK())', '#,0.00'),
    'Total votes': ('SUM(Listings[Votes])', '#,0'),
}


def save(path, schema, **body):
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    if schema:
        body = {'$schema': BASE + schema + '/schema.json', **body}
    target.write_text(json.dumps(body, indent=2, ensure_ascii=False)+'\n', encoding='utf8')


def model():
    data = gzip.compress((ROOT/'data/outlets.csv').read_bytes(), mtime=0)
    payload = base64.b64encode(data).decode('ascii')
    types = {'int64':'Int64.Type', 'string':'type text','double':'type number'}
    pairs = ', '.join('{"'+key+'", '+types[val]+'}' for key,val in COLUMNS.items())
    query = ['let',
             '    Compressed = Binary.FromText(Text.Combine({']
    query += ['        "'+payload[i:i+8000]+'"' + (',' if i+8000<len(payload) else '')
              for i in range(0,len(payload),8000)]
    query += ['    }), BinaryEncoding.Base64),',
              '    Raw = Csv.Document(Binary.Decompress(Compressed, Compression.GZip), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
              '    Header = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),',
              '    Blanks = Table.ReplaceValue(Header, "", null, Replacer.ReplaceValue, {"Rating","Cost"}),',
              '    Typed = Table.TransformColumnTypes(Blanks, {'+pairs+'}, "en-US")',
              'in', '    Typed']
    table = dict(name='Listings',
                 columns=[dict(name=k,sourceColumn=k,dataType=v,summarizeBy='none')
                          for k,v in COLUMNS.items()],
                 measures=[dict(name=k,expression=e,formatString=f)
                           for k,(e,f) in MEASURES.items()],
                 partitions=[dict(name='Listings',mode='import',
                                  source=dict(type='m',expression=query))])
    save(MODEL+'/definition.pbism','item/semanticModel/definitionProperties/1.0.0',
         version='1.0',settings={})
    save(MODEL+'/model.bim',None,compatibilityLevel=1567,
         model=dict(culture='en-US',sourceQueryCulture='en-US',
                    defaultPowerBIDataSourceVersion='powerBI_V3',tables=[table]))


def field(name):
    kind = 'Column' if name in COLUMNS else 'Measure'
    assert name in COLUMNS or name in MEASURES
    return {kind:dict(Expression=dict(SourceRef=dict(Entity='Listings')),Property=name)}


def visual(i,kind,title,pos,roles,sort=None):
    key = f'{i:020x}'
    state = {}
    for role,fields in roles.items():
        state[role] = dict(projections=[dict(field=field(f),queryRef='Listings.'+f,
                                               nativeQueryRef=f) for f in fields])
    query = dict(queryState=state)
    if sort:
        query['sortDefinition'] = dict(sort=[dict(field=field(sort),direction='Descending')])
    def literal(value):
        return dict(expr=dict(Literal=dict(Value=value)))
    labels = dict(show=literal('true'),text=literal("'"+title+"'"),
                  fontSize=literal('13D'),bold=literal('true'))
    objects = dict(title=[dict(properties=labels)],
                   border=[dict(properties=dict(show=literal('true'),radius=literal('8D')))])
    x,y,w,h = pos
    save(f'{REPORT}/definition/pages/{PAGE}/visuals/{key}/visual.json',
         'item/report/definition/visualContainer/2.1.0',name=key,
         position=dict(x=x,y=y,width=w,height=h,z=i,tabOrder=i),
         visual=dict(visualType=kind,query=query,visualContainerObjects=objects,
                     drillFilterOtherVisuals=True))


def report():
    save('Zomato.pbip','pbip/pbipProperties/1.0.0',version='1.0',
         artifacts=[dict(report=dict(path=REPORT))],settings=dict(enableAutoRecovery=True))
    save(REPORT+'/definition.pbir','item/report/definitionProperties/2.0.0',
         version='4.0',datasetReference=dict(byPath=dict(path='../'+MODEL)))
    def page(file,schema,**kw):
        save(REPORT+'/definition/'+file+'.json','item/report/definition/'+schema,**kw)
    page('version','versionMetadata/1.0.0',version='2.0.0')
    page('report','report/2.0.0',themeCollection=dict(baseTheme=dict(
        name='CY24SU06',reportVersionAtImport='5.55',type='SharedResources')),
        resourcePackages=[dict(name='SharedResources',type='SharedResources',
            items=[dict(name='CY24SU06',path='BaseThemes/CY24SU06.json',type='BaseTheme')])])
    page('pages/pages','pagesMetadata/1.0.0',pageOrder=[PAGE],activePageName=PAGE)
    page('pages/'+PAGE+'/page','page/2.0.0',name=PAGE,displayName='Zomato | Market explorer',
         displayOption='FitToPage',width=1280,height=800)
    for i,dim in enumerate(['Country','City','Cuisine']):
        visual(i+1,'slicer',dim if i<2 else 'First cuisine',(16,16+i*260,222,248),{'Values':[dim]})
    for i,metric in enumerate(['Outlets','Mean stars','Online delivery','Rated outlets']):
        visual(i+4,'card',metric,(254+i*255,16,243,120),{'Values':[metric]})
    visual(8,'clusteredBarChart','Outlets by first cuisine',(254,150,496,302),
           {'Category':['Cuisine'],'Y':['Outlets']},'Outlets')
    visual(9,'clusteredColumnChart','Outlets by local price tier (1 to 4)',(762,150,500,302),
           {'Category':['Tier'],'Y':['Outlets']})
    visual(10,'tableEx','City comparison in local cost units',(254,466,1008,318),
           {'Values':['Country','City','Outlets','Rated outlets','Mean stars',
                      'Mean cost for two','Online delivery','Total votes']},'Outlets')


if __name__ == '__main__':
    model()
    report()
