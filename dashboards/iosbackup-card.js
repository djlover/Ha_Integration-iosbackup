class IOSBackupCard extends HTMLElement {
  constructor() { super(); this.attachShadow({mode:"open"}); }
  setConfig(config) { this.config=config; this.render(); }
  set hass(hass) {
    this._hass=hass;
    if (!this.registry && !this.loading) {
      this.loading=true;
      hass.callWS({type:"config/entity_registry/list"}).then(rows=>{
        this.registry=rows.filter(r=>r.platform==="iosbackup"&&!r.disabled_by);
        this.render();
      }).catch(()=>{this.loading=false;});
    }
    this.render();
  }
  getCardSize(){return 8;}
  render(){
    if(!this._hass||!this.config)return;
    const h=this._hass, root=this.shadowRoot;
    root.replaceChildren();
    const style=document.createElement("style");
    style.textContent=`
      ha-card{padding:18px;display:block} .header,.line,.actions{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
      .header{margin-bottom:16px} h2,h3,p{margin:0} .muted{color:var(--secondary-text-color)} .grow{flex:1}
      .panel{border:1px solid var(--divider-color);border-radius:16px;padding:16px;margin-top:14px}
      .stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px}
      .stat{background:var(--secondary-background-color);padding:12px;border-radius:12px}
      .stat strong{display:block;font-size:20px;margin-top:5px}
      .track{height:9px;border-radius:8px;background:var(--divider-color);overflow:hidden;margin:8px 0 16px}
      .fill{height:100%;background:var(--primary-color);transition:width .3s}
      button{border:1px solid var(--divider-color);border-radius:10px;padding:12px;color:var(--primary-text-color);background:var(--secondary-background-color);cursor:pointer;font:inherit}
      button:disabled{opacity:.4;cursor:default} .danger{color:var(--error-color)} .good{color:var(--success-color,#21966c)}
      .phone{width:54px;height:76px;color:var(--primary-color);flex:none} .details{display:grid;gap:8px;margin:16px 0}
      .actions{margin-top:16px} .error{color:var(--error-color);margin-top:10px}
    `;
    root.append(style);
    const el=(tag,txt,cls,parent)=>{const e=document.createElement(tag);if(txt!=null)e.textContent=txt;if(cls)e.className=cls;if(parent)parent.append(e);return e;};
    const card=el("ha-card",null,null,root);
    const header=el("div",null,"header",card);
    const icon=el("ha-icon",null,null,header);icon.setAttribute("icon","mdi:cellphone-arrow-down");
    const title=el("div",null,"grow",header);el("h2","iOS Backup",null,title);el("p","Backup di iPhone e iPad","muted",title);
    const groups=new Map();
    for(const r of this.registry||[]){
      if(!r.device_id)continue;
      if(!groups.has(r.device_id))groups.set(r.device_id,[]);
      groups.get(r.device_id).push(r);
    }
    const row=(g,key)=>g.find(r=>r.unique_id?.endsWith("_"+key));
    const state=(g,key)=>h.states[row(g,key)?.entity_id];
    const val=(g,key)=>state(g,key)?.state;
    const known=v=>v!=null&&!["unknown","unavailable",""].includes(v);
    const labels={on:"Sì",off:"No",healthy:"Operativo",paired:"Associato",wifi:"Wi-Fi",usb:"USB",running:"In esecuzione",starting:"Avvio",stopping:"Arresto",succeeded:"Riuscito",passed:"Superata",failed:"Fallito",idle:"Inattivo",offline:"Offline",interrupted:"Interrotto"};
    const fmt=v=>known(v)?(labels[v]||v):"Non disponibile";
    const date=v=>known(v)&&!isNaN(Date.parse(v))?new Date(v).toLocaleString("it-IT"):fmt(v);
    const bytes=v=>known(v)&&Number.isFinite(Number(v))?(Number(v)/1048576).toFixed(1)+" MB":"—";
    const stat=(parent,name,value)=>{const e=el("div",null,"stat",parent);el("span",name,"muted",e);el("strong",value,null,e);};
    const line=(parent,name,value)=>{const e=el("div",null,"line",parent);el("span",name,"muted grow",e);el("strong",value,null,e);};
    const bar=(parent,name,v)=>{const n=known(v)?Number(v):NaN;line(parent,name,Number.isFinite(n)?n.toFixed(1)+"%":"Non disponibile");const track=el("div",null,"track",parent);const fill=el("div",null,"fill",track);fill.style.width=Number.isFinite(n)?Math.max(0,Math.min(100,n))+"%":"0%";};
    const action=(parent,g,key,name,danger=false)=>{
      const s=state(g,key);if(!s)return;
      const b=el("button",name,danger?"danger":null,parent);b.disabled=s.state==="unavailable"||this.pending===s.entity_id;
      b.onclick=async()=>{if(danger&&!window.confirm("Interrompere il backup in corso?"))return;
        this.pending=s.entity_id;this.error="";this.render();
        try{await h.callService("button","press",{entity_id:s.entity_id});}catch(e){this.error=e.message||"Comando non riuscito";}finally{this.pending=null;this.render();}
      };
    };
    if(!groups.size)el("p","Nessun dispositivo rilevato. Verifica integrazione e permessi del registro entità.","muted",card);
    for(const [id,g] of groups){
      const panel=el("section",null,"panel",card);
      if(row(g,"device_count")){
        el("h3","Server",null,panel);const stats=el("div",null,"stats",panel);
        for(const [k,n] of [["device_count","Dispositivi"],["backup_in_progress_count","Backup attivi"],["wifi_health","Wi-Fi"],["usb_health","USB"]])stat(stats,n,fmt(val(g,k)));
        action(el("div",null,"actions",panel),g,"refresh_devices","Aggiorna dispositivi");continue;
      }
      const top=el("div",null,"header",panel);
      const phone=document.createElementNS("http://www.w3.org/2000/svg","svg");phone.setAttribute("viewBox","0 0 54 76");phone.setAttribute("class","phone");
      const rect=document.createElementNS(phone.namespaceURI,"rect");for(const [k,v] of Object.entries({x:8,y:2,width:38,height:72,rx:9,fill:"none",stroke:"currentColor","stroke-width":3}))rect.setAttribute(k,v);phone.append(rect);
      const notch=document.createElementNS(phone.namespaceURI,"rect");for(const [k,v] of Object.entries({x:20,y:8,width:14,height:4,rx:2,fill:"currentColor"}))notch.setAttribute(k,v);phone.append(notch);top.append(phone);
      const info=el("div",null,"grow",top);const dev=h.devices?.[id];el("h3",dev?.name_by_user||dev?.name||"Dispositivo Apple",null,info);
      el("p",fmt(val(g,"conn"))+" · "+(val(g,"online")==="on"?"Online":"Non online"),"muted",info);
      el("p",val(g,"charging")==="on"?"In carica":"Non in carica",val(g,"charging")==="on"?"good":"muted",info);
      bar(panel,"Batteria",val(g,"battery"));
      const details=el("div",null,"details",panel);
      line(details,"Stato backup",fmt(val(g,"backup_state")));
      line(details,"Ultimo backup",date(val(g,"last_backup_at")));
      line(details,"Verifica integrità",fmt(val(g,"backup_check_state")));
      if(known(val(g,"last_backup_error")))line(details,"Ultimo errore",val(g,"last_backup_error"));
      if(["running","starting","stopping"].includes(val(g,"backup_state"))){
        el("h3","Backup in corso",null,panel);
        bar(panel,"Avanzamento complessivo",val(g,"overall_percent"));
        bar(panel,"File corrente",val(g,"current_file_percent"));
        line(panel,"Trasferimento file",bytes(val(g,"current_bytes"))+" / "+bytes(val(g,"current_total_bytes")));
        line(panel,"Ultima attività",date(val(g,"last_activity_at")));
      }
      const actions=el("div",null,"actions",panel);
      action(actions,g,"start_backup","Avvia backup");action(actions,g,"stop_backup","Interrompi backup",true);action(actions,g,"check_backup","Verifica integrità");action(actions,g,"resume_backup","Riprendi automatici");
    }
    if(this.error)el("p",this.error,"error",card);
  }
}
if(!customElements.get("iosbackup-card"))customElements.define("iosbackup-card",IOSBackupCard);
window.customCards=window.customCards||[];
window.customCards.push({type:"iosbackup-card",name:"iOS Backup",description:"Backup Apple devices and live progress"});
