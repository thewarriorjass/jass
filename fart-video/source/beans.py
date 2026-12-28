"""Beans: kidney beans with the little white scar"""
from gut import *
def mat_bean(name,c,c2,scar=(.95,.88,.74),es=.0):
    m=D.materials.new(name); t=NT(m); p=t.n('ShaderNodeBsdfPrincipled'); I=p.inputs; tc=t.n('ShaderNodeTexCoord'); n=t.n('ShaderNodeTexNoise',_Scale=5.,_Detail=6.,_Distortion=1.2); t.l(tc.outputs['Object'],n.inputs['Vector']); col=t.ramp(n.outputs[0],[(.34,c),(.66,c2)]).outputs[0]; at=t.n('ShaderNodeAttribute',attribute_name='scar'); mx=t.n('ShaderNodeMix',data_type='RGBA'); t.l(at.outputs['Fac'],mx.inputs[0]); t.l(col,mx.inputs[6]); mx.inputs[7].default_value=(*scar,1); t.l(mx.outputs[2],I['Base Color']); I['Roughness'].default_value=.22; I['Coat Weight'].default_value=1.; I['Coat Roughness'].default_value=.04; I['Subsurface Weight'].default_value=.12; I['Subsurface Radius'].default_value=(1,.3,.2); I['Subsurface Scale'].default_value=.12; n2=t.n('ShaderNodeTexNoise',_Scale=22.,_Detail=4.); t.l(tc.outputs['Object'],n2.inputs['Vector']); b=t.n('ShaderNodeBump',_Strength=.12,_Distance=.04); t.l(n2.outputs[0],b.inputs['Height']); t.l(b.outputs[0],I['Normal']); t.l(p.outputs[0],t.out.inputs[0]); return m
RED=((.30,.010,.012),(.55,.035,.028)); 
def bean_me(name,mat,seed=0,sub=5,bite=None):
    """length about 2 along x; the scar sits in the hollow (+z side is the back)"""
    me=ico(name,mat,sub); V=nrm(np.array([v.co for v in me.vertices])); r=np.random.default_rng(seed); P=V*np.array([1.08,.60,.62]); P[:,1]*=1-.06*V[:,0]**2; b=.37+r.uniform(-.05,.05); P[:,2]+=-b*V[:,0]**2+.10; k=np.exp(-(V[:,0]/.45)**2)*(V[:,2]<0); P[:,2]+=.20*k*np.clip(-V[:,2],0,1); P=P*(1+.03*fbm(V*1.4+seed*3,3))[:,None]
    sc=ss(1.,.55,np.hypot(V[:,0]/.26,V[:,1]/.11))*(V[:,2]<0)
    if bite is not None:
        for c,rad in bite: d=P-np.array(c); l=np.linalg.norm(d,axis=1); k=l<rad; P[k]=np.array(c)+d[k]/l[k][:,None]*rad*(1+.05*np.sin(d[k,0]*40)[:,None]) if k.any() else P[k]
    me.vertices.foreach_set('co',P.astype(np.float32).ravel()); a=me.attributes.new('scar','FLOAT','POINT'); a.data.foreach_set('value',sc.astype(np.float32)); me.update(); return me
