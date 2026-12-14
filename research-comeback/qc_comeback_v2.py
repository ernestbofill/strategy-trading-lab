from __future__ import annotations
from collections import defaultdict, deque
import datetime as dt
from itertools import islice
import math, statistics
from AlgorithmImports import *

POOL = "SPY_ETF"
START_YEAR = 2000
END_DATE = dt.date(2026, 12, 4)

INDEX_DD_PCT, INDEX_WINDOW_DAYS = 15.0, 90
STOCK_DD_PCT, LOW_DAYS, ABOVE_LOW_PCT, VOL_RATIO = 60.0, 90, 10.0, 1.2
COOLDOWN_DAYS, PRIMARY_H, HORIZONS = 548, 730, (365, 548, 730, 1095)
SECTOR_CAP_PCT, SECTOR_CAP_MIN = 0.30, 3
PER_TRADE, BUY_COST, SELL_COST, TAX_RATE = 200.0, 1.001 * 1.001, 0.999 * 0.999, 0.20
FIN_SECTOR, MAX_DL_ROWS = 103, 60
HLBL = {365: "12m", 548: "18m", 730: "24m", 1095: "36m"}
PLBL = HLBL.get(PRIMARY_H, f"{PRIMARY_H}d")
SEC_NAMES = {101:"Mat",102:"Cyc",103:"Fin",104:"RE",205:"Def",206:"Hlth",207:"Util",308:"Comm",309:"Engy",310:"Ind",311:"Tech",0:"Unk"}
SEC_FALLBACK = {"LEH":103,"BSC":103,"WM":103,"WAMU":103,"WB":103,"MER":103,"CFC":103,"FNM":103,"FRE":103,"CIT":103,"ABK":103,"SOV":103,"AIG":103,"NCC":103,"MBI":103,"SIVB":103,"SBNY":103,"FRC":103,"GM":102,"CC":102,"NT":311}
AUDIT_2008 = ("LEH","BSC","WM","WAMU","WB","MER","CFC","GM","FNM","FRE","AIG","CIT","NCC","ABK","MBI")
COMMON_ETFS = frozenset("SPY QQQ QQQQ IWM DIA VTI VOO IVV MDY IJH IJR XLF XLE XLK XLI XLV XLY XLP XLU XLB XLRE XLC EEM EFA FXI EWZ EWJ EWY EWT EWW EWC EWG EWU VEA VWO GLD SLV GDX GDXJ USO UNG DBC TLT IEF SHY AGG BND LQD HYG JNK TIP SDS SSO UPRO SPXU SPXL SPXS QID QLD TQQQ SQQQ SKF UYG FAZ FAS SRS URE DRV DRN TNA TZA UWM TWM DXD DDM SDOW UDOW DIG DUG ERX ERY NUGT DUST VXX UVXY SVXY VNQ IYR OIH SMH SOXL SOXS RTH BBH IBB XBI XRT XHB XOP XME KRE KBE ARKK JEPI SCHD".split())

def xirr(flows):
 if len(flows)<2:return None
 flows=sorted(flows,key=lambda x:x[0])
 if not(any(v<0 for _,v in flows)and any(v>0 for _,v in flows)):return None
 t0=flows[0][0]
 if flows[-1][0]<=t0:return None
 npv=lambda r:sum(v/((1.0+r)**((d-t0).days/365.0))for d,v in flows)
 lo,hi=-0.999,20.0
 if npv(lo)*npv(hi)>0:return None
 for _ in range(120):
  mid=(lo+hi)/2.0
  if npv(mid)>0:lo=mid
  else:hi=mid
 return(lo+hi)/2.0

class RollingStats:
 __slots__=("closes","vols","dvs","prev_sig")
 def __init__(self):
  self.closes,self.vols,self.dvs,self.prev_sig=deque(maxlen=252),deque(maxlen=50),deque(maxlen=50),False
 def push(self,c,v):
  if c>0 and not math.isnan(c):
   vf=0.0 if(v is None or math.isnan(v)or v<0)else v
   self.closes.append(c);self.vols.append(vf);self.dvs.append(c*vf)
 def ready(self):
  return len(self.closes)>=252 and len(self.vols)>=50
 def dv50(self):
  return sum(self.dvs)/len(self.dvs)if self.dvs else 0.0
 def eval(self):
  if not self.ready():
   self.prev_sig=False;return False,0.0
  c,h252=self.closes[-1],max(self.closes)
  if h252<=0:
   self.prev_sig=False;return False,0.0
  nc,nv=len(self.closes),len(self.vols)
  lo90=min(islice(self.closes,nc-LOW_DAYS,nc))
  v50=sum(self.vols)/50.0
  v5=sum(islice(self.vols,nv-5,nv))/5.0
  if lo90<=0 or v50<=0:
   self.prev_sig=False;return False,0.0
  dd=(c/h252-1.0)*100.0
  sig=dd<=-STOCK_DD_PCT and c>=lo90*(1.0+ABOVE_LOW_PCT/100.0)and(v5/v50)>=VOL_RATIO
  nb=sig and not self.prev_sig
  self.prev_sig=sig
  return nb,dd

class Lot:
 __slots__=("sym","ticker","fill_date","sig_dd","shares","b_shares","last_px","missed","delisted","sec","in_cap","in_uncap","in_noov","hz")
 def __init__(self,sym,ticker,fill_date,fill_open,sig_dd,b_open,sec,in_cap,in_uncap,in_noov):
  self.sym,self.ticker,self.fill_date,self.sig_dd=sym,ticker,fill_date,sig_dd
  self.shares=PER_TRADE/(BUY_COST*fill_open)
  self.b_shares=PER_TRADE/(BUY_COST*b_open)
  self.last_px,self.missed,self.delisted=fill_open,0,False
  self.sec,self.in_cap,self.in_uncap,self.in_noov=sec,in_cap,in_uncap,in_noov
  self.hz={h:dict(ps=False,cl=False,ed=None,ev=None,bv=None,bp=None,sold=False,rsn="OPEN")for h in HORIZONS}
 def any_open(self):
  return any(not s["cl"]for s in self.hz.values())
 def close(self,h,ed,epx,bpx,sold,rsn):
  s=self.hz[h]
  if s["cl"]:return
  f=SELL_COST if sold else 1.0
  s.update(cl=True,ps=False,ed=ed,ev=self.shares*epx*f,bv=self.b_shares*bpx*f,bp=bpx,sold=sold,rsn=rsn)
 def close_delisted(self,ed,epx,bpx):
  self.delisted=True
  for h in HORIZONS:self.close(h,ed,epx,bpx,True,"DELISTED")

class ComebackV2SurvivorshipFree(QCAlgorithm):
 def initialize(self):
  use_etf=POOL in("QQQ_ETF","SPY_ETF","QQQ_AND_SPY")
  self.is_coarse=POOL in("GFC_2008_COARSE","US_TOP500_COARSE")
  self.is_nq=POOL in("NASDAQ_TOP100","NASDAQ_TOP100_ALL","QQQ_ETF","QQQ_AND_SPY")
  self.bench_tk="QQQ"if self.is_nq else"SPY"
  if POOL=="GFC_2008_COARSE":
   self.test_start=dt.date(2008,1,1);self.set_start_date(2007,1,2);self.set_end_date(2011,12,31)
  elif use_etf:
   self.test_start=dt.date(2010,1,1);self.set_start_date(2009,6,1);self.set_end_date(END_DATE.year,END_DATE.month,END_DATE.day)
  else:
   self.test_start=dt.date(START_YEAR,1,1);self.set_start_date(max(1998,START_YEAR-1),1,2);self.set_end_date(END_DATE.year,END_DATE.month,END_DATE.day)
  self.set_cash(100000)
  self.universe_settings.resolution=Resolution.DAILY
  self.universe_settings.data_normalization_mode=DataNormalizationMode.ADJUSTED
  self.universe_settings.fill_forward=False
  self.bench_sym=self.add_equity(self.bench_tk,Resolution.DAILY,fill_forward=False,data_normalization_mode=DataNormalizationMode.ADJUSTED).symbol
  self.idx_sym=self.add_index("NDX",Resolution.DAILY,fill_forward=False).symbol if self.is_nq else None
  self.pool_syms,self.pool_yr,self.pool_sizes,self._last_sel=set(),None,{},set()
  self._audit_08,self.sec_map,self.sec_src={},{},defaultdict(int)
  self._qqq_s,self._qqq_yr,self._spy_s,self._spy_yr,self._spy_sent=set(),None,set(),None,False
  if POOL=="QQQ_ETF":self.add_universe(self.universe.etf("QQQ",self.universe_settings,self.select_etf))
  elif POOL=="SPY_ETF":self.add_universe(self.universe.etf("SPY",self.universe_settings,self.select_etf))
  elif POOL=="QQQ_AND_SPY":
   self.add_universe(self.universe.etf("QQQ",self.universe_settings,self.select_etf_qqq))
   self.add_universe(self.universe.etf("SPY",self.universe_settings,self.select_etf_spy))
  else:self.add_universe(self.select_fundamental)
  self.stats,self._last_bar_d={},{}
  self._last_gate_d=self._last_mkt_d=self.bench_last=None
  self._seeded_idx=False
  self.b_closes,self.idx_closes,self.dd15_age=deque(maxlen=252),deque(maxlen=252),10**9
  self.pending_buys,self.last_fill,self.last_fill_u={},{},{}
  self.all_lots,self.open_by_sym=[],defaultdict(list)
  self.max_open,self.worst_mtm,self.active_days,self.total_days=(0,None),(0.0,0,None),0,0
  self.max_open_u,self.worst_mtm_u=(0,None),(0.0,0,None)
  self.max_open_n,self.worst_mtm_n=(0,None),(0.0,0,None)
  self.sec_peak,self.sec_max_sh=defaultdict(int),defaultdict(float)

 @staticmethod
 def _bar(sl,sym):
  if sym is None or sym not in sl.bars:return None
  b=sl.bars[sym]
  return None if(b is None or getattr(b,"is_fill_forward",False))else b

 @staticmethod
 def _exch(f):
  sr=getattr(f,"security_reference",None)
  return getattr(sr,"exchange_id","")if sr is not None else""

 @staticmethod
 def _sec(f):
  ac=getattr(f,"asset_classification",None)
  return int(getattr(ac,"morningstar_sector_code",0)or 0)if ac is not None else 0

 def _sym_sec(self,sym):
  sc=self.sec_map.get(sym,0)
  if sc>0:return sc,"ms"
  try:
   f=getattr(self.securities[sym],"fundamentals",None)if sym in self.securities else None
   sc=self._sec(f)if f is not None else 0
   if sc==0 and hasattr(self,"fundamentals"):
    f2=self.fundamentals(sym)
    sc=self._sec(f2)if f2 is not None else 0
  except Exception:sc=0
  if sc>0:
   self.sec_map[sym]=sc;return sc,"ms"
  fb=SEC_FALLBACK.get(sym.value.upper(),0)
  return(fb,"fb")if fb>0 else(0,"unk")

 @staticmethod
 def _top_unique(cands,n):
  out,seen=[],set()
  for f in sorted(cands,key=lambda x:x.market_cap,reverse=True):
   cr=getattr(f,"company_reference",None)
   cid=getattr(cr,"company_id",None)if cr is not None else None
   if cid:
    if cid in seen:continue
    seen.add(cid)
   out.append(f)
   if len(out)>=n:break
  return out

 def _keep(self):
  return{s for s,ls in self.open_by_sym.items()if any(l.any_open()for l in ls)}

 def _fin(self,keep,base=None):
  des=(self.pool_syms if base is None else base)|keep
  if des==self._last_sel:return Universe.UNCHANGED
  self._last_sel=set(des)
  return list(des)

 def _sync_inter(self,yr):
  if self._qqq_s and self._spy_s:
   self.pool_syms=self._qqq_s&self._spy_s;self.pool_yr=yr;self.pool_sizes[yr]=len(self.pool_syms)

 def select_etf_qqq(self,cs):
  yr,keep=self.time.year,self._keep()
  if self._qqq_yr!=yr:
   syms={c.symbol for c in cs}
   if syms:self._qqq_s,self._qqq_yr=syms,yr;self._sync_inter(yr)
  return self._fin(keep,self._qqq_s)

 def select_etf_spy(self,cs):
  yr=self.time.year
  if self._spy_yr!=yr:
   syms={c.symbol for c in cs}
   if syms:self._spy_s,self._spy_yr=syms,yr;self._sync_inter(yr)
  if self._spy_sent:return Universe.UNCHANGED
  self._spy_sent=True;return[]

 def select_etf(self,cs):
  yr,keep=self.time.year,self._keep()
  if self.pool_yr==yr and self.pool_syms:return self._fin(keep)
  syms={c.symbol for c in cs}
  if syms:self.pool_syms,self.pool_yr,self.pool_sizes[yr]=syms,yr,len(syms)
  return self._fin(keep)

 def select_fundamental(self,fund):
  yr,keep=self.time.year,self._keep()
  if self.pool_yr==yr and self.pool_syms:return self._fin(keep)
  for f in fund:
   if f.has_fundamental_data:
    sc=self._sec(f)
    if sc>0:self.sec_map[f.symbol]=sc
  if self.is_coarse:
   cs=[f for f in fund if f.price>0 and f.dollar_volume>0 and f.symbol.value not in COMMON_ETFS]
   if not cs:return self._fin(keep)
   top500={f.symbol for f in sorted(cs,key=lambda x:x.dollar_volume,reverse=True)[:500]}
   sel=set(top500)
   if yr in(2007,2008):
    aset=set(AUDIT_2008)
    for f in cs:
     tk=f.symbol.value
     if tk in aset:
      if yr==2008 or tk not in self._audit_08:
       self._audit_08[tk]=(yr,bool(f.has_fundamental_data),float(f.dollar_volume),float(f.price),f.symbol in top500)
      if POOL=="GFC_2008_COARSE":sel.add(f.symbol)
   self.pool_syms,self.pool_yr,self.pool_sizes[yr]=sel,yr,len(sel)
   return self._fin(keep)
  valid=[f for f in fund if f.has_fundamental_data and f.market_cap>0 and f.price>0]
  if not valid:return self._fin(keep)
  if POOL=="NASDAQ_TOP100":sel=self._top_unique([f for f in valid if self._exch(f)in("NAS","NAQ")and self._sec(f)!=FIN_SECTOR],100)
  elif POOL=="NASDAQ_TOP100_ALL":sel=self._top_unique([f for f in valid if self._exch(f)in("NAS","NAQ")],100)
  elif POOL=="US_TOP500_NON_NASDAQ":sel=[f for f in self._top_unique(valid,500)if self._exch(f)not in("NAS","NAQ")]
  elif POOL=="US_TOP500_ALL":sel=self._top_unique(valid,500)
  else:raise ValueError(f"Unknown POOL: {POOL}")
  self.pool_syms,self.pool_yr,self.pool_sizes[yr]={f.symbol for f in sel},yr,len(sel)
  return self._fin(keep)

 def on_securities_changed(self,chg):
  for sec in chg.removed_securities:
   s=sec.symbol
   if s!=self.bench_sym and s!=self.idx_sym:self.stats.pop(s,None);self._last_bar_d.pop(s,None)
  new_s=[sec.symbol for sec in chg.added_securities if sec.symbol!=self.bench_sym and sec.symbol!=self.idx_sym]
  if not new_s:return
  for s in new_s:self.stats[s]=RollingStats()
  for i in range(0,len(new_s),100):
   batch=new_s[i:i+100]
   hist=self.history(batch,260,Resolution.DAILY)
   if hist is None or hist.empty:continue
   if getattr(hist.index,"nlevels",1)<2:
    if len(batch)==1 and"close"in hist.columns and"volume"in hist.columns:self._seed_sym(batch[0],hist)
    continue
   l0=set(hist.index.get_level_values(0).unique())
   for s in batch:
    k=s if s in l0 else(str(s.id)if str(s.id)in l0 else(str(s)if str(s)in l0 else None))
    if k is not None:
     sub=hist.loc[k]
     if"close"in sub.columns and"volume"in sub.columns:self._seed_sym(s,sub)

 def _seed_sym(self,sym,sub):
  rs=self.stats[sym]
  for c,v in zip(sub["close"].tolist(),sub["volume"].tolist()):rs.push(float(c),float(v))
  if rs.ready():rs.eval()
  if len(sub.index)>0 and hasattr(sub.index[-1],"date"):self._last_bar_d[sym]=sub.index[-1].date()

 def _seed_idx(self):
  self._seeded_idx=True
  for sym,tgt in((self.bench_sym,self.b_closes),(self.idx_sym,self.idx_closes)):
   if sym is None:continue
   h=self.history(sym,260,Resolution.DAILY)
   if h is None or h.empty or"close"not in h.columns:continue
   for c in h["close"].tolist():
    cf=float(c)
    if cf>0 and not math.isnan(cf):tgt.append(cf)
   if sym==self.bench_sym and tgt:self.bench_last=tgt[-1]

 def _upd_gate(self,today,bb,ib):
  if self._last_gate_d==today:return
  gi,gb=ib is not None and ib.close>0,bb is not None and bb.close>0
  if not gi and not gb:return
  self._last_gate_d=today
  if gi:self.idx_closes.append(float(ib.close))
  if gb:self.b_closes.append(float(bb.close));self.bench_last=float(bb.close)
  if len(self.b_closes)>=252:
   if not gb:return
   ref=self.b_closes
  else:
   if not gi:return
   ref=self.idx_closes
  if len(ref)>=252 and max(ref)>0 and((ref[-1]/max(ref)-1.0)*100.0)<=-INDEX_DD_PCT:self.dd15_age=0
  else:self.dd15_age+=1

 def _push_bars(self,sl,today):
  for s,b in sl.bars.items():
   if s==self.bench_sym or s==self.idx_sym or b is None or getattr(b,"is_fill_forward",False)or self._last_bar_d.get(s)==today:continue
   rs=self.stats.get(s)
   if rs is not None:rs.push(float(b.close),float(b.volume));self._last_bar_d[s]=today

 def on_data(self,slice):
  if not self._seeded_idx:self._seed_idx()
  today=self.time.date()
  bb,ib=self._bar(slice,self.bench_sym),self._bar(slice,self.idx_sym)
  dl_today=set()
  if len(slice.delistings)>0:
   bdl=float(bb.close)if(bb is not None and bb.close>0)else self.bench_last
   for s,dl in slice.delistings.items():
    dl_today.add(s)
    if dl.type==DelistingType.DELISTED and s in self.open_by_sym and bdl and bdl>0:
     epx=float(dl.price)if(dl.price is not None and dl.price>0)else None
     for l in self.open_by_sym[s]:
      if l.any_open():l.close_delisted(today,epx if epx is not None else l.last_px,bdl)
  self._upd_gate(today,bb,ib)
  if bb is None or bb.open<=0 or bb.close<=0:self._push_bars(slice,today);return
  if self._last_mkt_d==today:return
  self._last_mkt_d=today
  bo,bc=float(bb.open),float(bb.close)
  for s,ls in list(self.open_by_sym.items()):
   b=self._bar(slice,s)
   if b is None or b.open<=0:continue
   po=float(b.open)
   for l in ls:
    for h,st in l.hz.items():
     if st["ps"]and not st["cl"]:l.close(h,today,po,bo,True,f"TIME_{h}D")
  if self.pending_buys:
   open_sec,open_sec_n,open_syms_n=defaultdict(int),defaultdict(int),set()
   open_tot=open_tot_n=0
   for s0,ls in self.open_by_sym.items():
    for l in ls:
     if not l.hz[PRIMARY_H]["cl"]:
      if l.in_cap:open_tot+=1;open_sec[l.sec]+=1
      if l.in_noov:open_tot_n+=1;open_sec_n[l.sec]+=1;open_syms_n.add(s0)
   for s,(dd,tk,dv)in sorted(self.pending_buys.items(),key=lambda kv:(-kv[1][2],kv[1][1])):
    if s in dl_today:continue
    b=self._bar(slice,s)
    if b is None or b.open<=0:continue
    lf_c,lf_u=self.last_fill.get(s),self.last_fill_u.get(s)
    ok_c=lf_c is None or(today-lf_c).days>=COOLDOWN_DAYS
    ok_u=lf_u is None or(today-lf_u).days>=COOLDOWN_DAYS
    ok_n=s not in open_syms_n
    if not ok_c and not ok_u and not ok_n:continue
    sc,src=self._sym_sec(s)
    al_c=max(SECTOR_CAP_MIN,int(SECTOR_CAP_PCT*(open_tot+1)))if SECTOR_CAP_PCT>0 else 10**9
    al_n=max(SECTOR_CAP_MIN,int(SECTOR_CAP_PCT*(open_tot_n+1)))if SECTOR_CAP_PCT>0 else 10**9
    take_c=ok_c and(open_sec[sc]<al_c)
    take_n=ok_n and(open_sec_n[sc]<al_n)
    take_u=ok_u
    if not take_c and not take_u and not take_n:continue
    self.sec_src[src]+=1
    lot=Lot(s,tk,today,float(b.open),dd,bo,sc,take_c,take_u,take_n)
    self.all_lots.append(lot);self.open_by_sym[s].append(lot)
    if take_c:self.last_fill[s]=today;open_tot+=1;open_sec[sc]+=1
    if take_n:open_tot_n+=1;open_sec_n[sc]+=1;open_syms_n.add(s)
    if take_u:self.last_fill_u[s]=today
   self.pending_buys={}
  self._push_bars(slice,today)
  oc,ou,on,sec_day=[],[],[],defaultdict(int)
  for s,ls in list(self.open_by_sym.items()):
   b=self._bar(slice,s)
   for l in ls:
    if not l.any_open():continue
    if b is not None and b.close>0:l.last_px,l.missed=float(b.close),0
    else:
     l.missed+=1
     sec=self.securities[s]if s in self.securities else None
     if l.missed>=20 and(sec is None or sec.is_delisted or not sec.is_tradable):
      l.close_delisted(today,l.last_px,bc);continue
    held=(today-l.fill_date).days
    for h,st in l.hz.items():
     if not st["cl"]and not st["ps"]and held>=h:st["ps"]=True
    if not l.hz[PRIMARY_H]["cl"]:
     if l.in_cap:oc.append(l);sec_day[l.sec]+=1
     if l.in_uncap:ou.append(l)
     if l.in_noov:on.append(l)
  if today>=self.test_start:
   self.total_days+=1;no=len(oc)
   if no>0:self.active_days+=1
   if no>self.max_open[0]:self.max_open=(no,today)
   if no>=3:
    mtm=sum(l.shares*l.last_px for l in oc)/(no*PER_TRADE)-1.0
    if mtm<self.worst_mtm[0]:self.worst_mtm=(mtm,no,today)
   for sc,cnt in sec_day.items():
    if cnt>self.sec_peak[sc]:self.sec_peak[sc]=cnt
    if no>=10:
     sh=cnt/no
     if sh>self.sec_max_sh[sc]:self.sec_max_sh[sc]=sh
   for arr,mo_k,wm_k in((ou,"max_open_u","worst_mtm_u"),(on,"max_open_n","worst_mtm_n")):
    na=len(arr)
    if na>getattr(self,mo_k)[0]:setattr(self,mo_k,(na,today))
    if na>=3:
     m=sum(l.shares*l.last_px for l in arr)/(na*PER_TRADE)-1.0
     if m<getattr(self,wm_k)[0]:setattr(self,wm_k,(m,na,today))
  if today<self.test_start:return
  gate=self.dd15_age<=INDEX_WINDOW_DAYS
  for s in self.pool_syms:
   if s in dl_today or self._bar(slice,s)is None:continue
   rs=self.stats.get(s)
   if rs is None:continue
   nb,dd=rs.eval()
   if not nb or not gate:continue
   lf_c,lf_u=self.last_fill.get(s),self.last_fill_u.get(s)
   ok_c=lf_c is None or(today-lf_c).days>=COOLDOWN_DAYS
   ok_u=lf_u is None or(today-lf_u).days>=COOLDOWN_DAYS
   ok_n=not any(l.in_noov and not l.hz[PRIMARY_H]["cl"]and not l.hz[PRIMARY_H]["ps"]for l in self.open_by_sym.get(s,()))
   if not ok_c and not ok_u and not ok_n:continue
   self.pending_buys[s]=(dd,s.value,rs.dv50())

 def _win(self,lbl,lots,h,z=False):
  if not lots:return f"| {lbl} | 0 | – | – | – | – |"
  sf,bf,rs,bs,nd,n70=[],[],[],[],0,0
  for l in lots:
   st=l.hz[h];ev,bv,ed=st["ev"],st["bv"],st["ed"]
   if st["rsn"]=="DELISTED":
    nd+=1
    if ev/PER_TRADE-1.0<=-0.70:
     n70+=1
     if z:ev=0.0
   sf+=[(l.fill_date,-PER_TRADE),(ed,ev)];bf+=[(l.fill_date,-PER_TRADE),(ed,bv)]
   rs.append(ev/PER_TRADE-1.0);bs.append(bv/PER_TRADE-1.0)
  ir,bi=xirr(sf),xirr(bf)
  fi=lambda v:f"{v*100:.1f}%"if v is not None else"–"
  eg=f"{(ir-bi)*100:+.1f}"if(ir is not None and bi is not None)else"–"
  return f"| {lbl} | {len(lots)} ({nd} delist / {n70} ≤-70%) | {statistics.mean(rs)*100:+.1f}% / {statistics.median(rs)*100:+.1f}% | {statistics.mean(bs)*100:+.1f}% | {sum(r>0 for r in rs)/len(rs)*100:.0f}% / {sum(r>b for r,b in zip(rs,bs))/len(rs)*100:.0f}% | {fi(ir)} vs {fi(bi)} ({eg}) |"

 def _rot(self,lbl,lots,h,ed,bend,z=False):
  if not lots:return f"| {lbl} | 0 | – | – | – | – |"
  deps=[(l.fill_date,-PER_TRADE)for l in lots];rv=tv=bv=0.0
  for l in lots:
   st=l.hz[h]
   ev=0.0 if(z and st["rsn"]=="DELISTED"and(st["ev"]/PER_TRADE-1.0)<=-0.70)else st["ev"]
   bv+=l.b_shares*bend
   if st["sold"]and st["bp"]and st["bp"]>0:
    bp=st["bp"];rv+=(ev/(BUY_COST*bp))*bend;tv+=((ev-TAX_RATE*max(0.0,ev-PER_TRADE))/(BUY_COST*bp))*bend
   else:rv+=ev;tv+=ev
  ri,ti,bi=xirr(deps+[(ed,rv)]),xirr(deps+[(ed,tv)]),xirr(deps+[(ed,bv)])
  fi=lambda v:f"{v*100:.1f}%"if v is not None else"–"
  ep=f"{(ri-bi)*100:+.1f}"if(ri is not None and bi is not None)else"–"
  et=f"{(ti-bi)*100:+.1f}"if(ti is not None and bi is not None)else"–"
  return f"| {lbl} | {len(lots)} | {fi(ri)} (${rv:,.0f}) | {fi(ti)} (${tv:,.0f}) | {fi(bi)} (${bv:,.0f}) | {ep} / {et} |"

 def on_end_of_algorithm(self):
  ed,bend=self.time.date(),self.bench_last or 1.0
  for l in self.all_lots:
   for h in HORIZONS:
    if not l.hz[h]["cl"]:l.close(h,ed,l.last_px,bend,False,"END")
  lots=[l for l in self.all_lots if l.in_cap]
  ulots=[l for l in self.all_lots if l.in_uncap]
  nlots=[l for l in self.all_lots if l.in_noov]
  blots=[l for l in self.all_lots if l.in_uncap and not l.in_cap]
  only_cd=[l for l in self.all_lots if l.in_cap and not l.in_noov]
  only_no=[l for l in self.all_lots if l.in_noov and not l.in_cap]
  lgfc=[l for l in lots if l.fill_date.year in(2008,2009)]
  l07=[l for l in lots if l.fill_date.year>=2007]
  l00=[l for l in lots if 2000<=l.fill_date.year<=2002]
  lines=[
   "",f"================ COMEBACK V2 SURVIVORSHIP-FREE ({POOL} vs {self.bench_tk}) ================",
   f"Config: exit={PLBL} ({PRIMARY_H}d) | cooldown={HLBL.get(COOLDOWN_DAYS,f'{COOLDOWN_DAYS}d')} ({COOLDOWN_DAYS}d) | sector_cap={int(SECTOR_CAP_PCT*100)}% (min {SECTOR_CAP_MIN} lots)",
   "Pool sizes by Jan 1: "+", ".join(f"{y}:{n}"for y,n in sorted(self.pool_sizes.items())),
   f"Total buys: {len(lots)} (no-overlap: {len(nlots)}, uncapped: {len(ulots)}, cap-blocked: {len(blots)}) | {PLBL} active days: {self.active_days}/{self.total_days} ({self.active_days/max(1,self.total_days)*100:.0f}%)",
   f"Peak {PLBL} open (18m cd + 30% cap): {self.max_open[0]} lots (${self.max_open[0]*PER_TRADE:,.0f} on {self.max_open[1]}) | Worst MTM: {self.worst_mtm[0]*100:.1f}% ({self.worst_mtm[1]} lots on {self.worst_mtm[2]})",
   f"Peak {PLBL} open (no-overlap + 30% cap): {self.max_open_n[0]} lots (${self.max_open_n[0]*PER_TRADE:,.0f} on {self.max_open_n[1]}) | Worst MTM: {self.worst_mtm_n[0]*100:.1f}% ({self.worst_mtm_n[1]} lots on {self.worst_mtm_n[2]})",
   f"Peak {PLBL} open (uncapped): {self.max_open_u[0]} lots (${self.max_open_u[0]*PER_TRADE:,.0f} on {self.max_open_u[1]}) | Worst MTM: {self.worst_mtm_u[0]*100:.1f}% ({self.worst_mtm_u[1]} lots on {self.worst_mtm_u[2]})",
   "",f"--- 1. Key Windows ({PLBL} exit + $0 floor for <=-70% delistings) ---",
   "| Window | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |","|---|---|---|---|---|---|",
  ]
  for wlbl,wl in[("2000–02 Dot-Com",l00),("  — 2000 entries",[l for l in l00 if l.fill_date.year==2000]),("  — 2001 entries",[l for l in l00 if l.fill_date.year==2001]),("  — 2002 entries",[l for l in l00 if l.fill_date.year==2002]),("2007–26 (20y baseline)",l07),("2007–26 ($0 floor on <=-70% delist)",l07),("2008–09 GFC only",lgfc),("2008–09 GFC ($0 floor on <=-70% delist)",lgfc),("2020–26 Recent crashes",[l for l in lots if l.fill_date.year>=2020]),("Full run (all years)",lots),("Full run ($0 floor on <=-70% delist)",lots)]:
   lines.append(self._win(wlbl,wl,PRIMARY_H,"$0 floor"in wlbl))
  lines+=["","--- 2. Exit Horizon Comparison (2007–26 and 2000–02) ---","| Cohort & Exit | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |","|---|---|---|---|---|---|"]
  for h,hl in((365,"12m"),(548,"18m"),(730,"24m"),(1095,"36m")):lines.append(self._win(f"2007–26 @ {hl}",l07,h))
  for h,hl in((365,"12m"),(548,"18m"),(730,"24m"),(1095,"36m")):lines.append(self._win(f"2000–02 @ {hl}",l00,h))
  by_yr=defaultdict(list)
  for l in lots:by_yr[l.fill_date.year].append(l)
  lines+=["",f"--- 3. By Entry Year ({PLBL} exit) ---","| Year | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |","|---|---|---|---|---|---|"]
  for yr in sorted(by_yr):lines.append(self._win(str(yr),by_yr[yr],PRIMARY_H))
  dl=[l for l in lots if l.hz[PRIMARY_H]["rsn"]=="DELISTED"]
  lines+=["",f"--- 4. Trades Delisted Before {PLBL} Exit ({len(dl)} of {len(lots)} buys) ---"]
  for l in dl[:MAX_DL_ROWS]:
   st=l.hz[PRIMARY_H]
   lines.append(f"  {l.fill_date} -> {st['ed']}  {l.ticker:6s} [{SEC_NAMES.get(l.sec,'Unk'):4s}]  DD={l.sig_dd:5.1f}%  ret={(st['ev']/PER_TRADE-1)*100:+6.1f}%  {self.bench_tk}={(st['bv']/PER_TRADE-1)*100:+6.1f}%")
  if len(dl)>MAX_DL_ROWS:lines.append(f"  ... (+{len(dl)-MAX_DL_ROWS} more delisted trades)")
  lines+=["",f"--- 5. Rotate -> {self.bench_tk} Compounding (Pre-Tax & After 20% Tax, Held to {ed}) ---",f"| Exit | Buys | Rotate pre-tax IRR (end $) | Rotate after-20% tax IRR (end $) | {self.bench_tk} held-to-end IRR (end $) | Edge pre / tax |","|---|---|---|---|---|---|"]
  for h,hl in((365,"12m"),(548,"18m"),(730,"24m"),(1095,"36m")):
   lines.append(self._rot(f"Full run @ {hl}",lots,h,ed,bend))
   if h==PRIMARY_H:lines.append(self._rot(f"Full run @ {hl} ($0 floor)",lots,h,ed,bend,True))
  if l07 and len(l07)!=len(lots):
   lines.append(self._rot(f"2007–26 @ {PLBL}",l07,PRIMARY_H,ed,bend))
   lines.append(self._rot(f"2007–26 @ {PLBL} ($0 floor)",l07,PRIMARY_H,ed,bend,True))
  if POOL=="GFC_2008_COARSE"and lgfc and len(lgfc)!=len(lots):
   lines.append(self._rot(f"2008–09 GFC @ {PLBL}",lgfc,PRIMARY_H,ed,bend))
   lines.append(self._rot(f"2008–09 GFC @ {PLBL} ($0 floor)",lgfc,PRIMARY_H,ed,bend,True))
  if self.is_coarse:
   ltk,btk=defaultdict(list),defaultdict(list)
   for l in lgfc:ltk[l.ticker].append(l)
   for l in blots:
    if l.fill_date.year in(2008,2009):btk[l.ticker].append(l)
   lines+=["","--- 6. 2008 Financials & Distressed Coarse Audit (Zero Morningstar Filter) ---",f"| Ticker | Coarse seen (yr) | Has Morningstar fund? | 2008–09 buys ({PLBL} vs {self.bench_tk}) |","|---|---|---|---|"]
   for tk in AUDIT_2008:
    info=self._audit_08.get(tk)
    seen_s=f"Yes ({info[0]}, ${info[2]/1e6:.0f}M/d, {'top500'if info[4]else('force-added'if POOL=='GFC_2008_COARSE'else'outside top500')})"if info else"No"
    fund_s=("Yes"if info[1]else"NO (missed by Morningstar!)")if info else"–"
    parts=[f"{l.fill_date}->{l.hz[PRIMARY_H]['ed']} {l.hz[PRIMARY_H]['rsn']} {(l.hz[PRIMARY_H]['ev']/PER_TRADE-1)*100:+.1f}% (bench {(l.hz[PRIMARY_H]['bv']/PER_TRADE-1)*100:+.1f}%)"for l in ltk.get(tk,[])]
    parts+=[f"CAP-BLOCKED {l.fill_date} ({(l.hz[PRIMARY_H]['ev']/PER_TRADE-1)*100:+.1f}%)"for l in btk.get(tk,[])]
    lines.append(f"| {tk} | {seen_s} | {fund_s} | {'; '.join(parts)if parts else'0 buys'} |")
  lines+=[
   "",f"--- 7. Sector Cap Audit ({int(SECTOR_CAP_PCT*100)}% Cap, Min {SECTOR_CAP_MIN} Lots | {PLBL} Exit) ---",
   f"Sector lookup coverage: {self.sec_src['ms']} Morningstar, {self.sec_src['fb']} fallback, {self.sec_src['unk']} unknown",
   "| Variant | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |","|---|---|---|---|---|---|",
   self._win(f"Capped ({int(SECTOR_CAP_PCT*100)}% cap)",lots,PRIMARY_H),
   self._win("Uncapped (18m cd only)",ulots,PRIMARY_H),
   self._win("Blocked by 30% cap",blots,PRIMARY_H),
   "",f"| Rotate -> {self.bench_tk} Variant (@ {PLBL}) | Buys | Pre-tax IRR (end $) | After-20% tax IRR (end $) | {self.bench_tk} held (end $) | Edge pre / tax |","|---|---|---|---|---|---|",
   self._rot(f"Capped ({int(SECTOR_CAP_PCT*100)}% cap)",lots,PRIMARY_H,ed,bend),
   self._rot("Uncapped (18m cd only)",ulots,PRIMARY_H,ed,bend),
   "","| Sector | Buys (delist) | Blocked | Peak open (max % >=10) | Avg / Med ret | Win % |","|---|---:|---:|---:|---:|---:|",
  ]
  by_s,bl_s=defaultdict(list),defaultdict(int)
  for l in lots:by_s[l.sec].append(l)
  for l in blots:bl_s[l.sec]+=1
  for sc in sorted(set(by_s)|set(bl_s),key=lambda k:(-len(by_s[k]),-bl_s[k],k)):
   sl=by_s[sc]
   if sl:
    rs=[l.hz[PRIMARY_H]["ev"]/PER_TRADE-1.0 for l in sl]
    nd=sum(l.hz[PRIMARY_H]["rsn"]=="DELISTED"for l in sl)
    rm=f"{statistics.mean(rs)*100:+.1f}% / {statistics.median(rs)*100:+.1f}%"
    wp=f"{sum(r>0 for r in rs)/len(rs)*100:.0f}%"
   else:nd,rm,wp=0,"–","–"
   lines.append(f"| {SEC_NAMES.get(sc,str(sc))} | {len(sl)} ({nd}) | {bl_s[sc]} | {self.sec_peak[sc]} ({self.sec_max_sh[sc]*100:.0f}%) | {rm} | {wp} |")
  lines+=[
   "",f"--- 8. 18m Cooldown vs No-Overlap Per Ticker (Both {PLBL} Exit + {int(SECTOR_CAP_PCT*100)}% Cap) ---",
   "| Rule | Buys (delisted) | Trade avg / med | Bench avg | Win / Beat | Held IRR vs Bench (edge) |","|---|---|---|---|---|---|",
   self._win("18m cooldown + 30% cap",lots,PRIMARY_H),
   self._win("No-overlap + 30% cap",nlots,PRIMARY_H),
   self._win("Only in 18m cd (blocked by no-ov)",only_cd,PRIMARY_H),
   self._win("Only in no-ov (freed cap slot)",only_no,PRIMARY_H),
   "",f"| Rotate -> {self.bench_tk} (@ {PLBL}) | Buys | Pre-tax IRR (end $) | After-20% tax IRR (end $) | {self.bench_tk} held (end $) | Edge pre / tax |","|---|---|---|---|---|---|",
   self._rot("18m cooldown + 30% cap",lots,PRIMARY_H,ed,bend),
   self._rot("No-overlap + 30% cap",nlots,PRIMARY_H,ed,bend),
  ]
  if only_cd:
   lines.append(f"Trades ONLY in 18m cooldown ({len(only_cd)}):")
   for l in only_cd[:25]:
    st=l.hz[PRIMARY_H]
    lines.append(f"  {l.fill_date}->{st['ed']} {l.ticker:6s} [{SEC_NAMES.get(l.sec,'Unk'):4s}] {st['rsn']:9s} ret={(st['ev']/PER_TRADE-1)*100:+6.1f}% {self.bench_tk}={(st['bv']/PER_TRADE-1)*100:+6.1f}%")
  if only_no:
   lines.append(f"Trades ONLY in no-overlap ({len(only_no)}):")
   for l in only_no[:25]:
    st=l.hz[PRIMARY_H]
    lines.append(f"  {l.fill_date}->{st['ed']} {l.ticker:6s} [{SEC_NAMES.get(l.sec,'Unk'):4s}] {st['rsn']:9s} ret={(st['ev']/PER_TRADE-1)*100:+6.1f}% {self.bench_tk}={(st['bv']/PER_TRADE-1)*100:+6.1f}%")
  buf,blen=[],0
  for ln in lines:
   if buf and blen+len(ln)+1>3500:self.log("\n".join(buf));buf,blen=[],0
   buf.append(ln);blen+=len(ln)+1
  if buf:self.log("\n".join(buf))
