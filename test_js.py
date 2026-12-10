"""수업공방 앱의 자바스크립트 로직을 DOM 없이 검증한다 (dukpy 임베디드 엔진)."""
import re, json, dukpy

html = open("/workspace/work/yt_class_app/index.html", encoding="utf-8").read()
m = re.findall(r"<script>(.*?)</script>", html, re.S)
assert m, "script 태그를 찾지 못함"
code = m[-1]

STUB = r"""
var __store = {};
var localStorage = {
  getItem: function(k){ return (k in __store) ? __store[k] : null; },
  setItem: function(k,v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
function El(){ this.value=''; this.textContent=''; this.innerHTML=''; this.className=''; this.type='text';
  this.style={}; this.checked=false; this.rows=[]; this.selectedIndex=0; this.files=[];
  this.classList={add:function(){},remove:function(){},contains:function(){return false;}}; }
El.prototype.addEventListener=function(){};
El.prototype.appendChild=function(c){ this.children.push(c); return c; };
El.prototype.insertBefore=function(){};
El.prototype.remove=function(){};
El.prototype.querySelector=function(){ return new El(); };
El.prototype.scrollIntoView=function(){};
El.prototype.getAttribute=function(){ return ''; };
El.prototype.click=function(){};
var __els = {};
function E(s){ return __els[s] || (__els[s] = new El()); }
var document = {
  querySelector: function(s){ return __els[s] || (__els[s] = new El()); },
  querySelectorAll: function(){ return []; },
  getElementById: function(s){ return __els['#'+s] || (__els['#'+s] = new El()); },
  addEventListener: function(){},
  createElement: function(){ return new El(); },
  body: { appendChild:function(){}, removeChild:function(){} }
};
var navigator = {};
var location = { protocol:'file:', search:'' };
var window = { scrollTo:function(){}, location:{} };
var fetch = function(){ throw new Error('network disabled in test'); };
function URLShim(s){
  var m = /^(https?:)\/\/([^\/?#]+)(\/[^?#]*)?(\?[^#]*)?/.exec(s) || [];
  this.protocol = m[1] || 'https:';
  this.hostname = m[2] || '';
  this.pathname = m[3] || '/';
  this.search = m[4] || '';
  var q = this.search.replace(/^\?/,''), sp = {};
  q.split('&').forEach(function(p){ if(!p) return; var kv=p.split('=');
    sp[decodeURIComponent(kv[0])] = decodeURIComponent(kv[1]||''); });
  this.searchParams = { get: function(k){ return (k in sp) ? sp[k] : null; } };
}
var URL = URLShim;
if (!String.prototype.padStart) { String.prototype.padStart = function(n, c){ var s=String(this); c=c||' ';
  while (s.length<n) s=c+s; return s; }; }
if (!Array.prototype.forEach) { Array.prototype.forEach=function(f){ for(var i=0;i<this.length;i++) f(this[i],i,this); }; }
"""

harness = STUB + "\n" + code + r"""
var R = {};
R.parseIds = [
  parseVideoId('https://youtu.be/a0iBRRoDnDw?si=abc123'),
  parseVideoId('https://www.youtube.com/watch?v=a0iBRRoDnDw&t=42s'),
  parseVideoId('https://m.youtube.com/watch?v=a0iBRRoDnDw'),
  parseVideoId('https://www.youtube.com/shorts/a0iBRRoDnDw'),
  parseVideoId('https://www.youtube.com/embed/a0iBRRoDnDw'),
  parseVideoId('https://www.youtube.com/live/a0iBRRoDnDw'),
  parseVideoId('a0iBRRoDnDw'),
  parseVideoId('https://example.com/watch?v=a0iBRRoDnDw'),
  parseVideoId('아무 글자'),
  parseVideoId('')
];
R.srt = cleanTranscript('1\n00:00:01,000 --> 00:00:03,500\n안녕하세요 반갑습니다\n\n2\n00:00:03,500 --> 00:00:06,000\n오늘은 복합기 이야기입니다\n\n3\n00:00:06,000 --> 00:00:08,000\n오늘은 복합기 이야기입니다\n');
R.vtt = cleanTranscript('WEBVTT\n\n00:01.000 --> 00:03.000 align:start position:0%\n<c>렌탈은</c> 관리가 포함입니다\n\n00:03.000 --> 00:05.000\n구독료만 내면 됩니다');
R.dupPlain = cleanTranscript('첫 줄\n첫 줄\n둘째 줄\n\n셋째 줄');
R.tableHtml = mdBlocks('## 제목\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n\n- 하나\n- 둘\n').join('');
R.boldHtml = mdBlocks('**굵게** 그리고 `코드`').join('');
R.cost = costKrw('gemini-3.8-flash', {promptTokenCount:41250, candidatesTokenCount:1800, thoughtsTokenCount:320});
R.priceLite = priceOf('gemini-3.5-flash-lite');
R.priceFlash = priceOf('gemini-3.8-flash');
R.priceUnknown = priceOf('some-unknown-model');
E('#grade').value = '초등학교 3학년';
E('#alen').value = '보통';
E('#noVideo').checked = false;
S.video.id = 'a0iBRRoDnDw'; S.video.title = '테스트 영상'; S.video.author = '테스트 채널';
E('#tr').value = '복합기 렌탈이 구매보다 쌉니다';
R.promptA = buildPromptA();
E('#fmt').value = '쇼츠 60초';
E('#topic').value = '복합기 렌탈이 싼 이유';
E('#target').value = ''; E('#tone').value = ''; E('#budget').value = ''; E('#when').value = '';
R.promptB = buildPromptB();
R.body = JSON.stringify(buildBody('A', {noVideo:false, resolution:true, think:'LOW'}));
R.bodyNoVideo = JSON.stringify(buildBody('A', {noVideo:true, resolution:false, think:'NONE'}));
R.idJson = JSON.stringify(R);
"""

out = dukpy.evaljs([harness])
res = json.loads(out)

fails = []
def check(name, cond, got=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  -> " + str(got)[:160]))
    if not cond: fails.append(name)

ids = res["parseIds"]
check("youtu.be + si 파라미터", ids[0] == "a0iBRRoDnDw", ids[0])
check("watch?v= + t= 파라미터", ids[1] == "a0iBRRoDnDw", ids[1])
check("m.youtube.com", ids[2] == "a0iBRRoDnDw", ids[2])
check("shorts", ids[3] == "a0iBRRoDnDw", ids[3])
check("embed", ids[4] == "a0iBRRoDnDw", ids[4])
check("live", ids[5] == "a0iBRRoDnDw", ids[5])
check("ID 그대로", ids[6] == "a0iBRRoDnDw", ids[6])
check("다른 사이트 주소는 거부", ids[7] == "", ids[7])
check("한글 쓰레기 입력 거부", ids[8] == "", ids[8])
check("빈 입력 거부", ids[9] == "", ids[9])

check("SRT 시간표 제거", "-->" not in res["srt"] and "00:00:01" not in res["srt"], res["srt"])
check("SRT 중복 줄 제거", res["srt"].count("오늘은 복합기 이야기입니다") == 1, res["srt"])
check("SRT 문장 유지", "안녕하세요 반갑습니다" in res["srt"], res["srt"])
check("VTT 태그/align 제거", ("<c>" not in res["vtt"] and "align" not in res["vtt"] and "렌탈은 관리가 포함입니다" in res["vtt"]), res["vtt"])
check("일반 텍스트 중복 제거", res["dupPlain"] == "첫 줄 둘째 줄 셋째 줄", res["dupPlain"])

check("표 렌더", "<table>" in res["tableHtml"] and "<th>A</th>" in res["tableHtml"], res["tableHtml"][:120])
check("목록 렌더", "<ul><li>하나</li>" in res["tableHtml"], res["tableHtml"][:160])
check("굵게/코드 렌더", "<strong>굵게</strong>" in res["boldHtml"] and "<code>코드</code>" in res["boldHtml"], res["boldHtml"])

c = res["cost"]
check("비용 계산(54원)", c and c["krw"] == 54, c)
check("토큰 합산", c and c["inTok"] == 41250 and c["outTok"] == 2120, c)
check("flash-lite 가격 매칭", res["priceLite"]["i"] == 0.30 and res["priceLite"]["o"] == 2.50, res["priceLite"])
check("flash 가격 매칭", res["priceFlash"]["i"] == 0.75, res["priceFlash"])
check("모르는 모델 기본가", res["priceUnknown"]["i"] == 0.75, res["priceUnknown"])

pa = res["promptA"]
for sec in ["## ① 지금 상황", "## ② 핵심 포인트", "## ③ 장단점", "## ④ 확장성", "## ⑤ 미래 비전", "## ⑥ 그 외 조언", "## 근거 확인"]:
    check("교육자료 프롬프트 포함 " + sec, sec in pa, pa[:80])
check("교육자료 프롬프트에 영상 링크", "youtube.com/watch?v=a0iBRRoDnDw" in pa, pa[:200])
check("교육자료 프롬프트에 자막 반영", "복합기 렌탈이 구매보다 쌉니다" in pa, pa[-200:])

pb = res["promptB"]
for sec in ["## 0.", "## 1. 벤치마크 해부표", "## 2. 기획서와 제목 5안", "## 4. Veo 영상 프롬프트", "## 5. Suno 프롬프트", "## 6. 업로드 세트", "## 7. 냉정 검증"]:
    check("대본 프롬프트 포함 " + sec, sec in pb, pb[:80])
check("마스터 규칙 포함", "복제 금지" in pb and "확인된 것만 쓴다" in pb, "rule missing")
check("포맷 분기 포함", "-14 LUFS" in pb and "1080×1920" in pb, "format missing")

body = json.loads(res["body"])
check("요청에 fileData(유튜브)", body["contents"][0]["parts"][0].get("fileData", {}).get("fileUri", "").endswith("a0iBRRoDnDw"), body["contents"][0]["parts"][0])
check("요청에 mimeType", body["contents"][0]["parts"][0].get("fileData", {}).get("mimeType") == "video/mp4", body["contents"][0]["parts"][0])
check("mediaResolution 설정", body["generationConfig"].get("mediaResolution") == "MEDIA_RESOLUTION_LOW", body["generationConfig"])
check("thinking LOW", body["generationConfig"].get("thinkingConfig", {}).get("thinkingLevel") == "LOW", body["generationConfig"])
check("systemInstruction 존재", "systemInstruction" in body, list(body.keys()))

body2 = json.loads(res["bodyNoVideo"])
check("영상 없이 모드: fileData 없음", "fileData" not in json.dumps(body2), body2["contents"][0]["parts"][0])
check("영상 없이 모드: thinkingConfig 없음", "thinkingConfig" not in body2["generationConfig"], body2["generationConfig"])

print()
print("실패:", len(fails), fails if fails else "")
