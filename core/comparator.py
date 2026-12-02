HTTP_METHODS={'get','post','put','patch','delete','options','head','trace'}

def _add(out,category,summary,details,severity,location):
    out.append({'category':category,'summary':summary,'details':details,'severity':severity,'breaking':severity=='Breaking','location':location})

def _operations(spec):
    out={}
    for path,item in spec.get('paths',{}).items():
        if isinstance(item,dict):
            for method,op in item.items():
                if method.lower() in HTTP_METHODS and isinstance(op,dict): out[(path,method.lower())]=op
    return out

def _compare_schema(old,new,loc,out):
    if not isinstance(old,dict) or not isinstance(new,dict): return
    ot,nt=old.get('type'),new.get('type')
    if ot and nt and ot!=nt: _add(out,'Schema',f'Type changed at {loc}',f"Schema type changed from '{ot}' to '{nt}'.",'Breaking',loc)
    old_req=set(old.get('required',[]) or []); new_req=set(new.get('required',[]) or [])
    for name in sorted(new_req-old_req): _add(out,'Schema',f"Property '{name}' is now required",f"Property '{name}' at {loc} changed from optional to required.",'Breaking',f'{loc}.{name}')
    op=old.get('properties',{}) or {}; np=new.get('properties',{}) or {}
    if isinstance(op,dict) and isinstance(np,dict):
        for name in sorted(op.keys()-np.keys()): _add(out,'Schema',f"Property '{name}' removed",f"Property '{name}' existed at {loc} but is missing from the new schema.",'Breaking',f'{loc}.{name}')
        for name in sorted(np.keys()-op.keys()):
            sev='Review' if name in new_req else 'Informational'
            _add(out,'Schema',f"Property '{name}' added",f"New property at {loc}.{name}. Required: {name in new_req}.",sev,f'{loc}.{name}')
        for name in sorted(op.keys()&np.keys()): _compare_schema(op[name],np[name],f'{loc}.{name}',out)
    if ot=='array' and nt=='array': _compare_schema(old.get('items',{}),new.get('items',{}),loc+'[]',out)

def _compare_parameters(old,new,path,method,out):
    a={(p.get('name'),p.get('in')):p for p in old.get('parameters',[]) if isinstance(p,dict)}
    b={(p.get('name'),p.get('in')):p for p in new.get('parameters',[]) if isinstance(p,dict)}
    for key in sorted(a.keys()-b.keys(),key=str): _add(out,'Parameter',f"Parameter '{key[0]}' removed from {method.upper()} {path}",f"Older parameter location: {key[1]}.",'Breaking',f'{method.upper()} {path}')
    for key in sorted(b.keys()-a.keys(),key=str):
        req=bool(b[key].get('required',False)); _add(out,'Parameter',f"Parameter '{key[0]}' added to {method.upper()} {path}",f"New parameter location: {key[1]}. Required: {req}.",'Review' if req else 'Informational',f'{method.upper()} {path}')
    for key in sorted(a.keys()&b.keys(),key=str):
        if not a[key].get('required',False) and b[key].get('required',False): _add(out,'Parameter',f"Parameter '{key[0]}' is now required",f"Parameter in '{key[1]}' changed from optional to required.",'Breaking',f'{method.upper()} {path}')
        _compare_schema(a[key].get('schema',{}),b[key].get('schema',{}),f'{method.upper()} {path} parameter {key[0]}',out)

def _media_schemas(obj):
    content=obj.get('content',{}) if isinstance(obj,dict) else {}
    return {m:v['schema'] for m,v in content.items() if isinstance(v,dict) and isinstance(v.get('schema'),dict)}

def _compare_body(old,new,path,method,out):
    a,b=old.get('requestBody',{}),new.get('requestBody',{})
    if a and not b: _add(out,'Request body',f'Request body removed from {method.upper()} {path}','The older operation documented a request body, but the new one does not.','Breaking',f'{method.upper()} {path}'); return
    if not a or not b: return
    if not a.get('required',False) and b.get('required',False): _add(out,'Request body',f'Request body is now required for {method.upper()} {path}','Clients may no longer omit the request body.','Breaking',f'{method.upper()} {path}')
    x,y=_media_schemas(a),_media_schemas(b)
    for media in sorted(x.keys()&y.keys()): _compare_schema(x[media],y[media],f'{method.upper()} {path} requestBody ({media})',out)

def _compare_responses(old,new,path,method,out):
    a,b=old.get('responses',{}) or {},new.get('responses',{}) or {}
    for status in sorted(a.keys()-b.keys(),key=str): _add(out,'Response',f'Response {status} removed from {method.upper()} {path}',f"Response status '{status}' is no longer documented.",'Breaking',f'{method.upper()} {path}')
    for status in sorted(b.keys()-a.keys(),key=str): _add(out,'Response',f'Response {status} added to {method.upper()} {path}',f"Response status '{status}' is newly documented.",'Informational',f'{method.upper()} {path}')
    for status in sorted(a.keys()&b.keys(),key=str):
        x,y=_media_schemas(a[status]),_media_schemas(b[status])
        for media in sorted(x.keys()&y.keys()): _compare_schema(x[media],y[media],f'{method.upper()} {path} response {status} ({media})',out)

def compare_specs(old_spec,new_spec):
    out=[]; a,b=_operations(old_spec),_operations(new_spec)
    for path,method in sorted(a.keys()-b.keys()): _add(out,'Endpoint',f'Removed {method.upper()} {path}','Endpoint existed in the older spec but is missing in the newer one.','Breaking',f'{method.upper()} {path}')
    for path,method in sorted(b.keys()-a.keys()): _add(out,'Endpoint',f'Added {method.upper()} {path}','New endpoint in the newer specification.','Informational',f'{method.upper()} {path}')
    for path,method in sorted(a.keys()&b.keys()):
        old,new=a[(path,method)],b[(path,method)]
        _compare_parameters(old,new,path,method,out); _compare_body(old,new,path,method,out); _compare_responses(old,new,path,method,out)
    order={'Breaking':0,'Review':1,'Informational':2}
    return sorted(out,key=lambda c:(order[c['severity']],c['category'],c['summary']))
