const Pptx=require("pptxgenjs"), deck=new Pptx()
const D=require("../site/data.json"),A=D.af
const ink="182638",rust="A03722",muted="475665",white="FFFFFF",pale="F7F3ED"
const repo="https://github.com/random-guy-05/unfinished",site="https://random-guy-05.github.io/unfinished/",grant=D.chosen.reporter
const studies=["ellinor","carebank","periheart"],names=["Ellinor","CAREBANK","PERIHEART"]
deck.layout="LAYOUT_WIDE"; deck.title="Unfinished"; deck.author="Unfinished"
let slide,fg
function page(cue,sources,bg=white){
 slide=deck.addSlide();slide.background={color:bg};fg=bg===ink?white:ink
 slide.addNotes(cue)
}
function text(str,x,y,w,size,kind="body",color=fg,url){
 const serif=["title","italic","serif"].includes(kind)
 slide.addText(str,{objectName:kind==="title"?"Title":str.slice(0,45),x:x/72,y:y/72,w:w/72,h:size*1.25/72,fontFace:serif?"Times New Roman":"Arial",fontSize:size,italic:kind==="italic",bold:kind==="bold",color,margin:0,paraSpaceAfter:0,paraSpaceBefore:0,wrap:true,valign:"top",...(url?{hyperlink:{url}}:{})})
}
function art(path,x,y,w,h,altText){
 slide.addImage({path,x:x/72,y:y/72,w:w/72,h:h/72,altText})
}
function foot(s){text(s,46,500,878,11,"body",muted)}
function title(s){text(s,44,48,883,40,"title")}
function table(rows,widths,x,y,height){
 const cells=rows.map((row,i)=>row.map((str,j)=>({text:str,options:{align:j?"right":"left",color:i&&j===1?rust:ink,bold:!i||j===1,fill:i%2?pale:white}})))
 slide.addTable(cells,{x:x/72,y:y/72,w:widths.reduce((a,b)=>a+b)/72,colW:widths.map(w=>w/72),rowH:height/72,fontFace:"Arial",fontSize:17,margin:[0,.12,0,.12],border:{type:"none"},autoPage:false,valign:"middle"})
}
page("NIH listed a UC Davis heart fellowship as terminated. I wanted to know how much of the science we could still do with public data.",[grant,"Henry Gray, Anatomy of the Human Body, 1918, plate 496. https://commons.wikimedia.org/wiki/File:Gray496.png"])
art("../site/heart.png",494,52,437,427,"Left atrium and ventricle, Gray’s Anatomy, 1918")
text("Unfinished",40,143,453,89,"title")
text("A heart study’s",46,270,440,40,"serif")
text("missing cell",46,314,440,43,"italic",rust)
text("UC Davis fellowship F31HL168956",46,482,440,14,"body",muted)
text("Gray’s Anatomy, 1918, fig. 496",675,491,260,12,"italic",muted)
page("We screened almost fifty-six hundred awards. You’d need the actual sensor to test that smartphone device. But driving time to a heart clinic? We could estimate that.",[repo+"/blob/main/data/analysis/cardio_funnel.json",repo+"/blob/main/site/data.json",site+"#grants"],pale)
title("What could public data still tell us?")
text("We screened 5,590 NIH awards affected by funding disruptions. We published notes on 15 projects, including these three.",46,135,835,21)
const projects=[["R01HL144928","A smartphone test for heart disease","The team needs a physical sensor to test the device."],["R01MD019298","Travel time to congenital heart care","Public records can estimate driving times to clinics."],["F31HL168956","Inflammation in the atrium","Human tissue data can reveal which cells carry NLRP3 RNA."]]
projects.forEach(([id,name,desc],i)=>{
 const y=239+i*79
 text(id,46,y+4,175,16,"bold",i===2?rust:muted)
 text(name,233,y,673,24,"serif",i===2?rust:ink)
 text(desc,234,y+34,673,16,"body",muted)
})
foot("Grant Witness and NIH RePORTER, December 2026. A change in funding status alone cannot tell us what work a lab completed.")
page("We built Unfinished so you can search 632 awards. We wrote up 15 of them. Here’s the UC Davis fellowship.",[site+"#grants",repo+"/blob/main/site/grants.json"])
title("The grant directory")
text("Search "+require("../site/grants.json").length+" candidate awards by grant number, institution or project title. For "+D.orphans.length+" selected grants, we explain which questions public data can answer.",46,125,866,21)
art("assets/directory.png",42,208,605,246,"Directory search for F31HL168956 showing the expanded UC Davis fellowship review")
art("assets/directory-qr.png",713,215,168,168,"QR code for the live grant directory")
text("Open the directory",703,394,230,20,"bold",ink,site+"#grants")
foot("Unfinished grant directory, December 2026. The search shown here returns the UC Davis fellowship.")
page("The team wanted to know if stretching heart tissue activates an inflammation sensor called NLRP3. That could help explain how atrial fibrillation starts. We asked which cells carry the RNA for that sensor.",[grant,"https://commons.wikimedia.org/wiki/File:Gray493.png"])
title("Which cells belong in the model?")
art("assets/atrium.png",38,169,417,303,"Right chambers of the heart, Gray’s Anatomy, figure 493")
text("The proposed experiment",489,163,425,26,"serif",rust)
text("Apply strain to tissue made of heart muscle cells and fibroblasts. Does it activate NLRP3, an inflammation sensor linked to atrial fibrillation?",489,212,414,19)
text("Our question",489,356,420,26,"serif",rust)
text("Which cells carry NLRP3 RNA in human atria?",489,400,414,21)
foot("NIH RePORTER, F31HL168956. Planned end July 31, 2025. Recorded termination August 28, 2025. Illustration from Gray’s Anatomy, 1918.")
page("See all that red? That’s the share of NLRP3 RNA we found in macrophages, a type of immune cell. The proposed model used heart muscle cells and fibroblasts. It left out macrophages.",[repo+"/blob/main/site/data.json"])
title("Macrophages held most of the NLRP3 RNA")
text("Macrophages are immune cells. They accounted for 62–78% of NLRP3 RNA.",46,133,858,20,"body",muted)
const series=["Macrophages","Heart muscle","Other cells"].map((name,i)=>({name,labels:names,values:studies.map(c=>{const s=A.share[c];return Math.round([s.Macrophage,s.Cardiomyocyte,100-s.Macrophage-s.Cardiomyocyte][i]*10)/1000})}))
slide.addChart(deck.ChartType.bar,series,{x:.55,y:2.38,w:12.1,h:3.21,barDir:"bar",barGrouping:"stacked",catAxisOrientation:"maxMin",valAxisMinVal:0,valAxisMaxVal:1,catAxisLabelFontSize:14,catAxisLabelFontFace:"Arial",valAxisHidden:true,showLegend:true,legendPos:"t",legendFontSize:14,chartColors:["B33E24","213C57","617683"],showValue:true,dataLabelPosition:"ctr",dataLabelFormatCode:"0.0%",dataLabelColor:white,dataLabelFormatBold:true,dataLabelFormatFontSize:10,catAxisLineShow:false,showCatName:false,catAxisMajorTickMark:"none",valGridLine:{style:"none"},gapSizePct:48,overlap:100})
text("The proposed tissue left out macrophages.",46,423,860,29,"italic",rust)
foot("Ellinor, 34 donors. CAREBANK, 47. PERIHEART, 54. The fourth study measured whole cells and lacked a comparable muscle group.")
page("So what about that little blue slice? RNA from immune cells can slip into heart muscle samples. We estimated that background for each donor. In all three studies, the median signal stayed below it.",[repo+"/tree/main/data/analysis"])
title("Could stray RNA explain the muscle signal?")
text("We used six immune markers to estimate how much RNA from immune cells entered each donor’s heart muscle sample.",46,137,855,21)
table([["Study","NLRP3","GSDMD"],...studies.map((c,i)=>[names[i],...["NLRP3","GSDMD"].map(g=>A.amb[c].Cardiomyocyte.tests[g].fold_over_ambient+"×")])],[181,119,122],46,225,53)
text("1× matches the expected background.",516,236,391,28,"serif",rust)
text("Median NLRP3 stayed below that mark in all three studies. GSDMD, our comparison gene, exceeded it in all three.",516,328,391,18)
foot("Median ratio to estimated background in heart muscle nuclei. Values below 1× do not rule out low expression.")
page("On these maps, dark dots mark NLRP3. Red marks stronger macrophage signals. The two tended to overlap in all eight sections we could analyze.",[repo+"/blob/main/data/analysis/spatial_nlrp3.json"])
title("Where did the signals overlap?")
text("In all eight sections we could test, spots with stronger macrophage markers tended to contain more NLRP3 RNA.",46,131,864,19)
art("assets/map1.png",68,190,342,266,"Healthy right atrium")
art("assets/map0.png",565,188,268,260,"Remodeled right atrium")
text("Healthy atrium",172,461,270,16,"bold")
text("Remodeled atrium",612,461,290,16,"bold")
foot("Red indicates macrophage signal. Dark dots mark NLRP3 RNA. Heart Cell Atlas HCAHeartST10238251 and GSE331446 section 9A.")
page("Did people with atrial fibrillation have more NLRP3 RNA? Each dot is one donor. The averages differ slightly, but none of our 32 comparisons reached statistical significance after correction.",[repo+"/blob/main/data/analysis/af_ellinor.json",repo+"/blob/main/scripts/analyze_af.py"])
title("Did NLRP3 RNA differ with atrial fibrillation?")
text("Each dot represents one donor. Diamonds show group means with 95% confidence intervals.",46,115,875,18)
text("18 donors with AF and 16 without AF. The macrophage panel uses a wider vertical scale.",46,146,875,16,"body",muted)
art("assets/af-donors.png",42,171,876,284.7,"Donor NLRP3 expression by cell type. Adjusted p-values range from 0.79 to 0.90.")
text("None of the 32 comparisons reached significance after correction.",46,454,876,21,"italic",rust)
foot("Ellinor left atrial cohort. Vertical axis: log(1 + mean counts per 10,000). Mann–Whitney tests with Benjamini–Hochberg correction.")
page("RNA can’t tell us whether the sensor switches on. So I’d put two tissue samples under the same strain, add macrophages to just one, and see if that changes which cells respond.",[grant,site,repo],ink)
text("What changes when we",44,91,880,62,"serif")
text("add macrophages?",44,160,880,67,"italic","FFAA90")
text("Compare the original tissue model with one that includes macrophages under the same load. Measure whether NLRP3 activates in each cell type.",48,289,810,24)
text("Explore the tissue maps",48,466,300,17,"bold",white,site+"#summary")
text("Browse the grant directory",353,466,340,17,"bold",white,site+"#grants")
text("Code and data",735,466,210,17,"bold",white,repo)
deck.writeFile({fileName:"Unfinished_pitch.pptx"}).then(()=>require("node:child_process").execFileSync("soffice",["--headless","--convert-to","pdf","Unfinished_pitch.pptx"]))
