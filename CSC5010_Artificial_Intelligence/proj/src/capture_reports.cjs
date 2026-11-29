// Render actual saved stdout in Chromium and capture it; print reports to PDF.
const fs=require('fs');const path=require('path');
const {chromium}=require('playwright');
(async()=>{
 const root=path.resolve(__dirname,'..');
 const browser=await chromium.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 const page=await browser.newPage({viewport:{width:1250,height:1000},deviceScaleFactor:1});
 const mode=process.argv[2]||'logs';
 if(mode==='logs'){
  for(const file of fs.readdirSync(path.join(root,'report/logs')).filter(x=>x.endsWith('.html'))){
   await page.goto('file://'+path.join(root,'report/logs',file));await page.evaluate(()=>document.fonts.ready);
   await page.screenshot({path:path.join(root,'report/assets',file.replace('.html','.png')),fullPage:true});
  }
 }else{
  for(const file of fs.readdirSync(path.join(root,'report')).filter(x=>/^Project[1-4].*\.html$/.test(x))){
   await page.goto('file://'+path.join(root,'report',file));await page.evaluate(()=>document.fonts.ready);
   await page.pdf({path:path.join(root,'report',file.replace('.html','.pdf')),format:'A4',printBackground:true,displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="font-size:8px;width:100%;text-align:center;color:#64748b"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',margin:{top:'15mm',bottom:'18mm',left:'17mm',right:'17mm'}});
  }
 }
 await browser.close();
})();
