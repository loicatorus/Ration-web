"""Bilan minéraux-vitamines NASEM 2021.
Les équations explicitement codées sont documentées; les autres nutriments utilisent
les cibles configurées par l'utilisateur jusqu'à ajout d'une équation vérifiée.
"""
MINERALS=['ca','p','mg','k','na','cl','s','co','cu','i','fe','mn','se','zn','cr']
VITAMINS=['vitA','vitD','vitE','vitK','thiamin','riboflavin','niacin','pantothenic','vitB6','biotin','folate','vitB12','choline']

def reqs(group,dmi):
    bw=float(group.get('weight') or 0); milk=float(group.get('milk') or 0); gest=float(group.get('gestation') or 0)
    lact='lait' in str(group.get('type','')).lower()
    r={}
    # Absorbed or dietary requirements explicitly available from NASEM chapter examples/equations.
    r['ca_abs_g']=0.90*dmi + (1.03*milk if lact else 0) # milk factor lower Holstein bound
    r['p_abs_g']=(1.0*dmi + 0.0006*bw) + (0.9*milk if lact else 0)
    r['na_diet_g']=1.45*dmi + (0.4*milk if lact else 0)
    r['cl_diet_g']=(1.11*dmi + (1.0*milk if lact else 0))/0.92
    r['k_diet_g']=2.5*dmi + (0.2*bw if lact else 0.07*bw)
    # Mg uses diet-specific absorption; expose requirement as user/NASEM-model target unless K and supplemental share known.
    r['mn_abs_mg']=0.0026*bw + (0.03*milk if lact else 0) + (0.00042*bw if gest>=190 else 0)
    return r

def balance(state):
    rows=list(state.get('ration',[]))+list(state.get('topdress',[])); ingredients=state.get('ingredients',[])
    dmi=sum(float(r.get('kg',0))*float(ingredients[r['i']].get('dm') or 0)/100 for r in rows)
    supply={k:0.0 for k in MINERALS+VITAMINS}
    missing={k:[] for k in supply}
    for r in rows:
        f=ingredients[r['i']]; dmkg=float(r.get('kg',0))*float(f.get('dm') or 0)/100
        for k in supply:
            v=f.get(k)
            if v is None: missing[k].append(f.get('name','?')); continue
            # minerals ca..s are %DM => g/d; trace ppm => mg/d; vitamins retain declared units per kg DM
            if k in ['ca','p','mg','k','na','cl','s']: supply[k]+=dmkg*float(v)*10
            elif k in ['co','cu','i','fe','mn','se','zn','cr']: supply[k]+=dmkg*float(v)
            else: supply[k]+=dmkg*float(v)
    needs=reqs(state.get('group',{}),dmi)
    return {'dmi':dmi,'supply':supply,'missing':missing,'requirements':needs,
      'calculated':{
       'ca_abs_requirement_g':needs['ca_abs_g'],
       'p_abs_requirement_g':needs['p_abs_g'],
       'na_diet_requirement_g':needs['na_diet_g'],
       'cl_diet_requirement_g':needs['cl_diet_g'],
       'k_diet_ai_g':needs['k_diet_g'],
       'mn_abs_ai_mg':needs['mn_abs_mg']}}
