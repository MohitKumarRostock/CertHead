"use strict";
// node browser.cjs NEW_DIRECTORY [EXAMPLES_DIRECTORY]
const {chromium}=require("playwright-core");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const {createHash}=require("node:crypto");
const {pathToFileURL}=require("node:url");
const index=path.resolve(__dirname,"index.html");
const widths=[300,320,365,385,390,450,451,480,560,561,680,700,701,820,821,900,1090,1091,1280];
const groups={
 head:["head","head_low","head_high"],history:["history","sdk"],
 finite:["tie","adjustment","main","delayed","inspection","hidden","stress"],
 joint:["joint","joint_relaxed"],language:["orders","orders_swap"]
};

(async()=>{
 if(!process.argv[2])throw Error("A new output directory is required");
 const out=path.resolve(process.argv[2]);
 const base=path.resolve(process.argv[3]||path.join(__dirname,"../examples"));
 fs.mkdirSync(out);
 const linked=JSON.parse(fs.readFileSync(path.join(base,"../language/summary.json")));
 const keys=Object.values(groups).flat();
 const filenames=keys.map(k=>k+".json").sort();
 for(const f of ["inputs","reports"])assert.deepEqual(fs.readdirSync(path.join(base,f)).filter(x=>x.endsWith(".json")).sort(),filenames);
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM});
 try{
  const errors=[];
  const page=await browser.newPage({acceptDownloads:true,offline:true});
  const url=pathToFileURL(index).href;
  page.setDefaultTimeout(4500);
  page.on("request",r=>{if(r.url()!==url)errors.push(r.url());});
  page.on("pageerror",e=>errors.push(String(e)));
  page.on("console",m=>{if(m.type()==="error")errors.push(m.text());});
  await page.goto(url);
  const $=selector=>page.locator(selector);
  const rows=selector=>$(selector+" tbody tr").evaluateAll(ns=>ns.map(x=>[...x.cells].map(c=>c.textContent)));
  const captures=[365,1280];
  assert.deepEqual(JSON.parse(await $("#pipeline-data").textContent()),linked);
  let layouts=0,downloads=0,periods=0,details=0,copyFeedback=0,variantClicks=0;
  async function linkedPanel(key){
   const x=linked.variants[key];
   assert.equal(await $("#pipeline button[aria-pressed=true]").getAttribute("data-variant"),key);
   assert.equal(await $("#study").inputValue(),key);
   assert.equal(await $("#linked-command").textContent(),"python -ISB run.py pipeline");
   assert.equal(await $("#files h2").textContent(),"Reproduce the 30-request assessment");
   for(const [label,value] of Object.entries({mse:x.squared_error,ratio:x.transcript_ratio,margin:x.margin,
                                                both:x.both_wrong+" / "+x.held_out,floor:x.error_floor,primary:x.primary_wrong})){
    assert.equal(await $("#linked-"+label).textContent(),String(value));
   }
  }
const cases=JSON.parse(fs.readFileSync(path.join(base,"../proof/results.json"))).cases;
  const ids=await $("#study option").evaluateAll(ns=>ns.map(x=>x.value));
  assert.equal(await $("#groups button[aria-pressed=true]").getAttribute("data-kind"),"frontier");
  assert.equal(await $("#study").inputValue(),"frontier");
  assert.deepEqual([...ids].sort(),Object.keys(cases).sort());
  const comma=n=>n.toLocaleString("en-US");
  const count=t=>t.counts.flat().reduce((x,y)=>x+y);
  const wrong=t=>t.counts.reduce((s,r)=>s+r[1]+r[4],0);
  const expected=ids.map(k=>{
   const x=cases[k];
   return [String(wrong(x.input)),comma(count(x.input)),x.margins[2]];
  });
  let extraLayouts=0,extraDownloads=0,extraControls=0;
  for(const key of ids){
   const x=cases[key],t=x.input;
   await $("#study").selectOption(key);
   assert.equal(await $("#files").isVisible(),false);
   assert.equal(await $("#front-file").isVisible(),true);
   assert.equal(await $("#score").textContent(),x.margins[2]);
   assert.equal(await $("#double-count").textContent(),comma(wrong(t))+" / "+comma(count(t)));
   assert.equal(await $("#small-tally .active").textContent(),String(wrong(t)));
   assert.equal(await $("#finding").evaluate(x=>x.classList.contains("positive")),x.decision==="all_original_optima");
   assert.equal(await $("#case-screen").textContent(),"certhead-unified screen "+key+".json");
   assert.equal(await $("#case-command").textContent(),"certhead-unified assess "+key+".json --out "+key+".report.json");
   assert.equal(await $("#case-verify").textContent(),"certhead-unified verify "+key+".json "+key+".report.json");
   if(["frontier","beyond","changed","no_saving"].includes(key))for(const width of captures){
    await page.setViewportSize({width,height:980});
    await page.screenshot({path:path.join(out,key+width+".png"),fullPage:true});
   }
   for(const box of await $("#detail details").all())await box.locator("summary").click();
   assert.deepEqual((await rows("#boundary-evidence")).map(row=>row.slice(1)),expected);
   assert.deepEqual((await rows("#totals")).map(row=>row.slice(1)),t.counts[0].map((n,j)=>[String(n),String(t.counts[1][j])]));
   assert.ok(!/NaN|undefined|Infinity/.test(await $("body").innerText()),key);
   for(const width of widths){
    await page.setViewportSize({width,height:980});
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width,key+" "+width);
    extraLayouts++;
   }
   const event=page.waitForEvent("download");
   await $("#save-case").click();
   const file=await event;
   assert.equal(file.suggestedFilename(),key+".json");
   await file.saveAs(path.join(out,key+".json"));
   assert.deepEqual(JSON.parse(fs.readFileSync(path.join(out,key+".json"))),t);
   extraDownloads++;
  }
  for(const key of ["beyond","changed","no_saving","frontier"]){
   await $("#controls button[data-scenario='"+key+"']").click();
   assert.equal(await $("#study").inputValue(),key);
   assert.equal(await $("#controls button[aria-pressed=true]").getAttribute("data-scenario"),key);
   extraControls++;
  }
  await $("#show-linked").click();
  assert.equal(await $("#pipeline").isVisible(),true);
  assert.equal(await $("#front-file").isVisible(),false);
  await linkedPanel("orders");
  const event=page.waitForEvent("download");
  await $("#save-linked").click();
  const file=await event;
  assert.equal(file.suggestedFilename(),"pipeline.json");
  await file.saveAs(path.join(out,"pipeline.json"));
  assert.deepEqual(fs.readFileSync(path.join(out,"pipeline.json")),fs.readFileSync(path.join(base,"../language/pipeline.json")));
  for(const [group,names] of Object.entries(groups)){
   await $("#groups button[data-kind='"+group+"']").click();
   assert.equal(await $("#groups button[aria-pressed=true]").getAttribute("data-kind"),group);
   assert.deepEqual(await $("#study option").evaluateAll(ns=>ns.map(x=>x.value)),names);
   for(const key of names){
    const source=f=>fs.readFileSync(path.join(base,f,key+".json"));
    const report=JSON.parse(source("reports")),r=report.result;
    await $("#study").selectOption(key);
    assert.equal(await $("#pipeline").isVisible(),group==="language");
    assert.equal(await $("#pipeline-link").isVisible(),group==="language");
    if(group==="language"){
     await linkedPanel(key);
     await $("#pipeline-link").click();
     for(const next of [key==="orders"?"orders_swap":"orders",key]){
      await $("#pipeline button[data-variant='"+next+"']").click();
      await linkedPanel(next);
      variantClicks++;
     }
    }
    assert.equal(await $("#study").inputValue(),key);
    assert.ok(await $("#mode").textContent());
    assert.ok(await $("#verdict").textContent());
    assert.equal(await $("#explanation").textContent(),report.decision.explanation);
    assert.equal(await $("#command").textContent(),"certhead-unified verify "+key+".json "+key+".report.json");
    for(const f of ["input","report"])assert.equal(await $("#"+f+"-hash").textContent(),report[f+"_sha256"]);
    for(const f of ["evidence","privacy","risk","limits"])assert.equal(await $("#"+f).textContent(),report.scope[f]);
    assert.equal(await $(".caveat").textContent(),"This assessment grants no operating permission.");
    for(const width of captures){
     await page.setViewportSize({width,height:980});
     await page.screenshot({path:path.join(out,key+width+".png"),fullPage:true});
    }
    for(const box of await $("details").all()){
     await box.locator("summary").click();
     assert.equal(await box.evaluate(x=>x.open),true);
     details++;
    }
    if(group==="head"){
     assert.deepEqual(await $("#graphic .exact").allTextContents(),[r.assessment_risk,String(r.privacy_ratio)]);
     assert.deepEqual((await rows("#channel")).map(row=>row.slice(1)),r.channel);
    }else if(group==="joint"){
     assert.deepEqual(await $("#graphic .exact").allTextContents(),r.rules.map(x=>x.ratio));
     assert.deepEqual((await rows("#detail > table")).map(row=>row.slice(1)),r.rules.map(x=>[x.instruction_ratio,x.ratio,x.margin]));
     assert.equal(await $("#finding").evaluate(x=>x.classList.contains("positive")),r.transcript.joint_support);
    }else if(group==="history"){
     const buttons=await $("#period-choices button").all();
     assert.deepEqual(await $("#period-choices button").allTextContents(),r.periods.map(x=>x.name));
     for(const [i,p] of r.periods.entries()){
      await buttons[i].click();
      const names=r.criterion_names||Object.keys(p.certificates);
      assert.equal(names.length,9);
      assert.deepEqual((await rows("#certificates")).map(row=>row.slice(1)),names.map(f=>[p.certificates[f].limit,p.certificates[f].status.toLowerCase()]));
      periods++;
     }
    }else{
     const f=r.finding;
     assert.deepEqual(await $(".margin").allTextContents(),f.margin_table[f.selected_allowance]);
     assert.deepEqual((await rows("#totals")).map(row=>row.slice(1)),r.input.counts[0].map((n,j)=>[String(n),String(r.input.counts[1][j])]));
     if(group==="finite"){
      assert.deepEqual(await $(".threshold").allTextContents(),f.first_failure.map(String));
      assert.deepEqual((await rows("#rules")).map(row=>row.slice(1)),[f.best_recorded_rule,f.revised_rule].map(x=>[x.mask.join(""),x.eligible,x.ineligible]));
     }else{
      const answers=["shipped","processing","unknown"];
      const paired=r.language.paired;
      assert.equal(paired.base.changes.length,0);
      assert.deepEqual(await rows("#changed"),paired.small.changes.map(x=>[x.id,...[x.before,x.after,x.reference].map(a=>answers[a])]));
      assert.deepEqual((await rows("#detail > table")).map(row=>row.slice(1)),[["16","17"],["20","20"],["12","13"]]);
     }
    }
    assert.ok(!/NaN|undefined|Infinity/.test(await $("body").innerText()),key);
    for(const width of widths){
     await page.setViewportSize({width,height:980});
     assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width,key+" "+width);
     layouts++;
    }
    await $("#copy").click();
    await page.waitForFunction(()=>document.querySelector("#feedback").textContent.length>0);
    const feedback=await $("#feedback").textContent();
    if(feedback!=="Command copied."){
     assert.equal(feedback,"Command selected. Use the copy action on your device.");
     assert.equal(await page.evaluate(()=>window.getSelection().toString()),await $("#command").textContent());
    }
    copyFeedback++;
    for(const [kind,folder,filename] of [["input","inputs",key+".json"],["report","reports",key+".report.json"]]){
     const event=page.waitForEvent("download");
     await $("#save-"+kind).click();
     const file=await event;
     assert.equal(file.suggestedFilename(),filename);
     await file.saveAs(path.join(out,filename));
     assert.deepEqual(fs.readFileSync(path.join(out,filename)),source(folder));
     downloads++;
    }
    await $("#identity summary").click();
   }
  }
  await $("#groups button[data-kind=head]").click();
  assert.equal(await $("#pipeline").isVisible(),false);
  assert.equal(await $("#pipeline-link").isVisible(),false);
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({format:"certhead.unified.reader.trial/1",
   html_sha256:createHash("sha256").update(fs.readFileSync(index)).digest("hex"),
   chromium:browser.version(),playwright_core:require("playwright-core/package.json").version,
   node:process.version,offline:true,studies:keys.length,widths,layouts,details,
   linked_variants:Object.keys(linked.variants).length,linked_variant_clicks:variantClicks,
   boundary_cases:ids.length,boundary_layouts:extraLayouts,boundary_input_exports:extraDownloads,
   boundary_selectors:extraControls,linked_report_matches:true,
   periods,copy_feedback:copyFeedback,identical_downloads:downloads,
   total_layouts:layouts+extraLayouts,total_downloads:downloads+extraDownloads+1,errors},null,2));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
