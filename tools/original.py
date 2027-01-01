"""Upstream tests, traces and original apps. All UI assets stay in the page."""
from pathlib import Path
import json
from dual import books, topics, e, href, fmt, links, sec, tags

root = Path(__file__).resolve().parents[1]
records = json.loads((root/'content/original.json').read_text('utf8'))
css = (root/'theme/original.css').read_text('utf8')
js = (root/'theme/original.js').read_text('utf8')
names = {'03':'hax', '34':'ds4'}
outputs = {'part-1/'+f+'.html' for f in ('original','hax-original','ds4-original')}

def code(x):
    return '<code>'+e(x)+'</code>'

def link(i, loc, text=''):
    b = records[i]
    anchor = 'https://github.com/'+b['project']+'/blob/'+b['rev']+'/'+loc
    return href(anchor, text or loc.replace('#L',' · L').replace('-L','–'))

def project(i):
    b = records[i]
    return href('https://github.com/'+b['project']+'/tree/'+b['rev'], b['project']+' @ '+b['rev'][:10])

def cmd(label, text, copy=True):
    button = '<button class="od-copy" type="button" hidden>复制</button>' if copy else ''
    return ('<div class="od-command"><div><span class="od-label">'+e(label)+'</span>'+button+
            '</div><pre><code>'+e(text)+'</code></pre></div>')

def box(id_, name, right, body, attr='', tiny=False):
    return (f'<details id="{e(id_)}" class="od-box'+(' od-tiny' if tiny else '')+'" '+attr+
            '><summary><span>'+name+'</span><span class="od-metric">'+e(right)+
            '</span></summary><div class="od-inside">'+body+'</div></details>')

def numbers(rows):
    return '<div class="od-numbers">'+''.join('<div><b>'+e(k)+'</b><small>'+e(v)+'</small></div>'for k,v in rows)+'</div>'

def steps(rows):
    return '<ol class="od-steps">'+''.join('<li><b>'+k+'</b>'+v+'</li>'for k,v in rows)+'</ol>'

def linejump(i, key):
    return href('#line-'+key,records[i]['lines'][key][0])

def groupjump(key, long=False):
    return href('#case-'+key,key+(' '+topics[key]['title'] if long else ''))

def short_note(x):
    return '<p class="od-path">'+x+'</p>'

def boxset(x):
    return '<div class="od-set">'+x+'</div>'

def page_block(i, body, menu, navlinks, page, hero, title):
    slug = names[i]
    side = navlinks(menu)+href(slug+'.html#features','返回源码指南 →')+href('original.html','两仓实测总览 →')
    side += '<div class="aside-title">按功能定位</div>'+navlinks([('case-'+k, k+'　'+topics[k]['title'])for k in records[i]['checks']])
    sibling = href('ds4-original.html','ds4 原仓实测 →') if i=='03' else href('hax-original.html','← hax 原仓实测')
    return page(slug+' · '+title,hero,(side,'<div class="od">'+body+'</div>'),active='original',
                pager=href('original.html','← 两仓实测')+sibling+href(slug+'.html#features','源码指南'))

def filter_set(kind, label, content, hint, selectors=None, per=12):
    opts = ''
    for key, name, choices in selectors or []:
        opts += '<label>'+e(name)+'<select data-select="'+key+'"><option value="">全部</option>'+''.join(
            '<option value="'+e(a)+'">'+e(b)+'</option>' for a,b in choices)+'</select></label>'
    return (f'<div class="od-filtered" id="list-{kind}" data-per="{per}" data-unit="{e(label)}">'
            '<div class="od-filter" hidden><label>查找'+e(label)+'<input type="search" spellcheck="false" autocomplete="off" placeholder="'+e(hint)+'"></label>'+
            opts+'<button type="button" data-reset>重置</button></div>'
            '<span class="od-counter" role="status" aria-live="polite"></span>'+boxset(content)+
            '<div class="od-navigation" hidden><button type="button" data-prev>上一页</button><span></span>'
            '<button type="button" data-next>下一页</button></div></div>')

# A source-level association is useful even when no standalone runtime exercise exists.
trace_titles = {'H01':'会话条目', 'H02':'事件接收', 'H04':'工具决策', 'H08':'参数增量',
                'H09':'传输重试','H14':'请求追踪'}
def more_apps(i,k):
    items=[href('#'+x['key'],x['title'])for x in records[i]['inputs']if k in x['groups']]
    if i=='03':
        if k in trace_titles:
            items.append(href('#trace','HTTP 现场 · '+trace_titles[k]))
        items.extend(href('#replay-'+v['回放'],v['回放']+' 回放')for v in records['replay']if k in v['对应'].split())
    if not items and k=='H11':
        return '仅定位到产品的系统提示构建与原测试。没有同名技能优先级的独立应用回放。'
    return '　'.join(items)

def group_contents(i):
    b = records[i]
    slug = names[i]
    t = '<p>先读原用例怎样造输入、判结果，再到产品代码停一次。首查顺序按选读目录组织，实际调用栈按断点现场从内向外列出。原测试通常会执行一组用例，临时断点用来定位其中一个。</p>'
    t += short_note('调试使用下方的调试构建。测试函数净行单列。每组的行计数来自整套测试，不能归给眼前这一条用例。')
    rows = []
    for k, c in b['checks'].items():
        g = topics[k]
        normal = bool(c['frames'])
        if normal:
            result = '已停在 C 业务函数'
        else:
            result = '缺模型 · U' if k=='D05' else '仅网页传输'
        size = str(c['size'])+' 行 C 测试' if normal else str(c['span'])+' 行 Python 定位跨度'
        name = '<span class="od-label">'+k+'</span>　'+e(g['title'])+'<small>'+e(c['argument'])+'</small>'
        body = '<p class="od-scope">'+e(g['ask'])+'</p>'
        body += tags([('先看原用例',link(i,c['testLink'],c['test'])+'　'+e(size)+short_note(link(i,c['testLink']))),
                      ('输入',e(c['argument'])),('原断言或预期',e(c['criterion'])),
                      ('换一个输入',link(i,c['nextLink'],c['example'])if c['nextLink']else'')])
        body += cmd('从项目根目录运行'+(' · 仅列条件，未通过' if k=='D05' else ''),c['run'],k!='D05')
        body += '<h4>从底层读回应用</h4>'
        body += '<p class="od-spine">'+' <span>→</span> '.join(linejump(i,v)for v in c['step'])+'</p>'
        body += tags([('前置', '　'.join(groupjump(j,True)for j in g['prev'])or'可从本组开始。'),
                      ('业务位置',link(i,c['source'],c['at'])+'　'+link(i,c['source'])),
                      ('回到产品',link(i,c['via'],c['call'])+'　·　'+link(i,c['main'],c['app']+' 入口')),
                      ('怎么排查',e(c['follow']))])
        if k in b['callbacks']:
            body += '<h4>经过函数指针时怎样继续</h4>'+short_note('先核回调调用点与实现绑定，再用下面的真实栈定位。')
            body += '<p class="od-spine">'+' <span>→</span> '.join(link(i,path,label) for label,path in b['callbacks'][k])+'</p>'
        if normal:
            body += '<h4>跟到断点</h4>'+cmd('终端 · 先用调试构建',c['debug'])
            body += cmd('进入 GDB 后依次执行', '\n'.join(c['commands']))
            body += '<p>本次停点的调用栈</p><p class="od-spine">'+' <span>←</span> '.join(
                link(i,path,fn+' · '+path.split('#')[-1])for fn,path in c['frames'])+'</p>'
        elif c['debug']:
            body += cmd('仅在网页恢复脚本中观察',c['debug'])
        else:
            body += '<p>原脚本尚未进入目标工作轮。无可报告的业务断点。</p>'
        n,hit,total,pos,zero,na = c['metrics']
        body += tags([('现场观察',e(c['observed'])),('核对位置','　'.join(link(i,v)for v in c['watches'])),
                      ('仍不能证明',e(c['limit'])),('可对照的入口',more_apps(i,k))])
        body += short_note(f'本组 {fmt(total)} 行，{hit} / {n} 个函数有选读行命中。正计数 {fmt(pos)}，零计数 {fmt(zero)}，无行计数 {fmt(na)}。')
        body += links([href(slug+'.html#feature-'+k,'对照 '+k+' 源码'),href('#build','构建与环境'),
                       href('#list-lines','查计数','od-for-'+k),href('#case-'+k,'本组书签')])
        rows.append(box('case-'+k,name,result,body,'data-result="'+('seen'if normal else 'limit')+'"'))
    return t+filter_set('cases','功能组',''.join(rows),'功能、用例、断点或编号',
                        [('result','断点证据',[('seen','C 业务断点'),('limit','条件不足或仅旁证')])] if i=='34' else [],per=20)

def line_contents(i):
    b = records[i]
    hax = i=='03'
    groups = {fn:g['id'] for g in books[i]['groups']for fn in g['keys']}
    totals = [sum(v[j] for v in b['lines'].values())for j in (2,3,4)]
    text = ('<p>每项只统计深读时选中的 C 实现。正计数表示至少执行过一次，零计数表示编译器有记录位但未走到。无行计数可能来自花括号、声明、编译条件或没有独立机器指令的语句，不能归入前两类。</p>'
            +numbers(zip(map(fmt,totals),['正计数 · 行','零计数 · 行','无行计数 · 行']))+
            '<p>快照来自 B 环境，冻结于断点与附加演示之前。'+
            ('含 159 组原测试。' if hax else '含 CPU 前端、状态、提示、提取器与原终端测试。')+
            '下方用物理行号列出三个互斥集合，逗号分隔，短横连接连续行。每个函数可点回固定提交。'+
            href('original.html#numbers','计量方法')+'</p>')
    text += '<p>展开函数，先看原测试中能找到的调用点，再核实际计数。标识符连成的静态路径只表明可能到达，不能把整套测试的计数归到路径起点。函数指针和事件派发另看分组内的绑定证据与断点。</p>'
    text += short_note('试试 '+code('=loop_run_tool'if hax else '=worker_run_turn')+' 精确查找。分组、计数状态与搜索条件取交集。')
    rows = []
    for key in groups:
        fn,p,a,z,u,segs = b['lines'][key]
        k = groups[key]
        status = 'hit' if a else 'zero' if z else 'none'
        state = {'hit':'有命中','zero':'有计数，未命中','none':'无行计数'}[status]
        title = code(fn)+'<small>'+e(k+'　'+p+' · '+str(len(segs))+' 段')+'</small>'
        body = '<p>'+groupjump(k,True)+'　·　'+href(names[i]+'.html#study-'+key,'回到深读函数')+'　·　'+href('#line-'+key,'本项书签')+'</p>'
        testloc,nearest,chosen=b['paths'][key]
        method='direct' if len(nearest)==1 else 'indirect' if nearest else 'unknown'
        def trail(nodes):
            return '<p class="od-spine">'+' <span>→</span> '.join(link(i,at,symbol+' · '+at.split('#')[-1]) for symbol,at in nodes)+' <span>→</span> '+e(fn)+'</p>'
        if nearest:
            body += '<h4>'+('测试中直接调用'if method=='direct' else '经辅助函数或其他业务实现到达')+'</h4>'
            body += short_note(link(i,testloc,'原测试函数')+'　下列行号指向对下一项的调用位置。')+trail(nearest)
            if chosen and chosen!=nearest:
                body += '<h4>从本组首查测试再看一次</h4>'+trail(chosen)
            elif chosen:
                body += short_note('这条路径也从本组的首查测试出发。')
        else:
            body += short_note('未找到从原 C 测试开始的同名静态调用路径。可回到该组检查回调、运行栈与条件分支。')
        if fn==b['checks'][k]['at'] and b['checks'][k]['frames']:
            body += '<p>'+href('#case-'+k,'实际停在本函数，查看调用栈与观察值')+'</p>'
        for rng,yes,no,blank in segs:
            body += '<h4>'+link(i,p+'#'+rng)+'</h4>'+tags([('正计数',code(yes or '—')),('零计数',code(no or '—')),('无行计数',code(blank or '—'))])
        attr = f'data-key="{e(fn)}" data-group="{k}" data-state="{status}" data-path="{method}" data-counts="{a},{z},{u}"'
        rows.append(box('line-'+key,title,state+' · '+str(a)+' / '+str(a+z+u)+' 行',body,attr,True))
    text += filter_set('lines','函数',''.join(rows),'函数名、文件或 =精确名称',
                       [('group','功能组',[(k,k+' '+topics[k]['title'])for k in b['checks']]),
                        ('state','执行情况',[('hit','有命中'),('zero','有计数，未命中'),('none','无行计数')]),
                        ('path','测试路径',[('direct','直接调用'),('indirect','间接可达'),('unknown','未定位')])])
    return text

def test_contents(i):
    b = records[i]
    hax = i=='03'
    text = ('<p>按 Meson 的注册名查 142 份 C 测试、16 份端到端脚本和 1 份构建检查。脚本中有 63 个端到端测试函数和 31 个构建检查方法。点开文件，可查测试函数与调用位置。</p>' if hax else
            '<p>列出六个相关 C 文件。Agent 默认入口有 24 处调用，另一个内嵌测试入口有 26 处。带参数另行返回的 4 处中，本次只见终端驱动进入。服务端 177 处调用对应 176 个不同函数。提示前缀有 4 处，会话文件的 17 处含条件分支，本次看到其中 11 个函数进入。点文件名和调用行核对开关。</p>')
    text += short_note('C 函数旁标记 B 套件是否记录到进入。同名函数被多次调用时，函数入口的计数不区分是哪一次。Python 用例只列定义。搜索按文件返回。')
    rows = []
    if b['options']:
        t_options = '<p>按程序分开查看。入口可定位不代表本次运行了该模式。terminal-fixtures 只设置目录，随后继续默认流程。</p>'
        for path in ('tests/ds4_agent_test.c','tests/ds4_test.c'):
            t_options += '<h4>'+e(path)+'</h4>'+'　'.join(link(i,loc,flag)for flag,loc in b['options']if loc.startswith(path+'#'))
        text += boxset(box('options','参数会把程序带去哪里？','原仓开关',t_options))
    for j,(p,(registered,fns)) in enumerate(b['tests'].items(),1):
        title = code(registered)+'<small>'+e(p)+'</small>'
        body = '<p>'+link(i,p+'#L1','打开固定文件')+'</p>'
        if hax:
            body += cmd('执行原注册组','meson test -C build --no-rebuild --verbose '+registered)
        if p=='ds4_server.c':
            body += '<p>'+code('test_responses_tool_stream')+' 以 false 与 true 调用两次。两条记录的调用行不同。</p>'
        body += '<ol>'
        for fn,s,t,line,entered in fns:
            body += '<li>'+link(i,p+f'#L{s}-L{t}',fn)
            if line and fn!='main':
                body += '　'+link(i,p+'#L'+str(line),'调用 L'+str(line))
            if entered>=0:
                body += '　<small>'+('已进入'if entered else '未记录进入')+'</small>'
            body += '</li>'
        label = '测试条目' if hax or p=='tests/test_web_recovery.c' else '调用位置'
        rows.append(box(f'reg-{j:03}',title,str(len(fns))+' 个'+label,body+'</ol>', 'data-type="'+p.split('.')[-1]+'"',True))
    return text+filter_set('tests','文件',''.join(rows),'文件、测试函数或注册名',
                            [('type','类型',[('c','C'),('py','Python')])] if hax else [])

def input_contents(i):
    t = '<p>下列名称分别指应用、参数模式和脚本。它们可以共享同一个程序。每项都标出已核范围，U 表示目前不能下结论。</p>'
    rows = []
    for r in records[i]['inputs']:
        missing = 'U' in r['status']
        top = e(r['title'])+'<small>'+e(r['path'].split('#')[0])+'</small>'
        body = '<p>'+link(i,r['path'])+'　'+ '　'.join(groupjump(k)for k in r['groups'])+'</p>'
        body += tags([('本次所见',e(r['detail'])),('条件与限制',e(r['limit']))])
        body += cmd('条件命令 · 先满足所列依赖'if missing else'从项目根目录运行',r['run'],not missing)
        rows.append(box(r['key'],top,r['status'],body,'data-condition="'+('wait' if missing else 'ran')+'"'))
    if i=='34':
        t += '<p>带变量的命令须先指定有效绝对路径、原生模型 ID 与隔离地址。MODEL 指兼容权重，BASE 指已就绪的服务，MODEL_ID 必须匹配该端。FRESH_OUTPUT 每次指向全新空路径。稀疏模型、外部客户端和评分快照各有独立前提。</p>'
    return t+filter_set('apps','入口',''.join(rows),'入口、命令、用途或功能号',
                         [('condition','当前证据',[('ran','有原仓运行'),('wait','条件未齐 · U')])]if i=='34'else [],per=10)

env='''<p>从下面的固定提交取得源码，保留可执行权限。在全新的隔离 Linux 环境、仓库根目录操作，不带入自己的账户配置、业务文件和凭据。预装依赖后只需本地回环。运行和调试使用不同的干净副本。</p>'''
a_h = """meson setup build --buildtype=debug
ninja -C build -j4"""
b_h = """meson setup build --buildtype=debug -Db_coverage=true
ninja -C build -j4
meson test -C build --no-rebuild --num-processes 2 --timeout-multiplier 5"""
a_d = """make -j3 cpu
make -j3 CORE_OBJS='$(CPU_CORE_OBJS)' DS4_LINK=cc DS4_LINK_LIBS='-lm -pthread' CFLAGS='-O2 -g -march=native -Wall -Wextra -std=c99 -D_GNU_SOURCE -fno-finite-math-only -DDS4_NO_GPU' test-frontends
make -j2 tests/test_prompt_prefix tests/test_session_state"""
b_d = """export CFLAGS='-O0 -g -march=native -Wall -Wextra -std=c99 -D_GNU_SOURCE -fno-finite-math-only -DDS4_NO_GPU --coverage'
make -j3 cpu tests/test_session_state tests/test_prompt_prefix
make -j3 CORE_OBJS='$(CPU_CORE_OBJS)' DS4_LINK=cc DS4_LINK_LIBS='-lm -pthread --coverage' test-frontends
./tests/test_session_state
./tests/test_prompt_prefix
./ds4-eval --self-test-extractors
python3 tests/ds4_agent_terminal_test.py ./ds4_agent_test"""

def environment(i):
    h = i=='03'
    t = '<p>'+project(i)+'　'+link(i,'LICENSE#L1','根许可')+'</p>'+env
    t += ('<p>本次用 Alpine 3.22.8、GCC 14.2、Python 3.12。以下为实测的一种构建方案。'+
          ('还用到 Meson 1.8、Ninja 兼容工具、pkg-config、libcurl 与 Jansson 的开发文件、Git、Bash、tmux 及常用 Unix 命令。'+
           link(i,'meson.build#L40-L47','查库版本')+'　'+link(i,'tests/meson.build#L203-L240','查脚本注册') if h else
           '使用 GNU Make、Bash、POSIX 线程和数学库。终端驱动另用 pyte 0.8.2 与 wcwidth。'+
           link(i,'Makefile#L422','查 CPU 目标')+'　'+link(i,'Makefile#L1487-L1511','查前端测试目标'))+'</p>')
    if not h:
        t += '<p>先构建 CPU 产品，再显式指定前端的对象与链接选项。保留单引号，交给 Make 展开变量。第二行会直接跑服务、Agent 与网页恢复。只敲默认目标可能走到 GPU 工具链。</p>'
    t += cmd('A · 常规运行',a_h if h else a_d)
    if h:
        t += cmd('复跑原套件 · 也可先到下一节跑一组','meson test -C build --no-rebuild --num-processes 3 --timeout-multiplier 4')
        t += '<p>看到 159 组成功。若个别终端组卡住，先看 tmux、伪终端与工作目录，再把并发改为 1 对照。调试请使用 B。</p>'
    else:
        t += '<p>看到两次读取超时先别判失败。原服务测试会故意只读到 29 和 51 字节。检查最后的 '+code('server: OK')+'、后续目标及整个命令退出状态。若出现旧对象、链接冲突或意外调用 nvcc，改用干净 CPU 副本。</p>'
    t += boxset(box('build-debug','想在函数里停下来看？','B · 调试构建',
        '<p>原仓源码不变。在另一份干净副本里启用行计数，使用 GCC 同版 gcov 与 GDB 15.2。固定测试套件跑完即留存计数，后续断点和演示在另一个副本中执行，或将 GCOV_PREFIX 指向新的临时目录。</p>'+
        cmd('B · 从头构建并跑原套件', b_h if h else b_d)+
        '<p>逐组进入调试器，从测试函数临时断点开始。若断点没有停住，先核提交、符号、编译优化与工作目录。若系统限制调试，保留未验证。不要用普通输出代替断点现场。</p>'))
    return t

pdb_check = """HAX_BIN="$PWD/build/hax" python3 -m pdb -c 'break 308' -c continue -c 'p out_file.read_bytes()' -c 'p kinds' -c 'p final.get("turns")' -c 'p final.get("outcome")' -c continue -c quit tests/e2e/test_oneshot.py test_json_stream </dev/null"""
http_client = """HAX_PROVIDER=openai-compatible HAX_OPENAI_BASE_URL=http://127.0.0.1:47821/v1 HAX_MODEL=mock HAX_MAX_TURNS=4 HAX_HTTP_MAX_RETRIES=2 HAX_HTTP_RETRY_BASE=100ms HAX_HTTP_IDLE_TIMEOUT=5s HAX_TRACE="$FRESH_TRACE" build/hax --no-session --json go </dev/null"""

def first_h():
    b = records['03']
    return ('<p>先看拒绝。即使本轮被取消，禁用工具仍有一条明确的拒绝记录。接着换成真正的 hax 程序，分开查工具提议、执行、文件内容与下一轮请求。</p>'+
        steps([('先用原 C 测试核对拒绝',cmd('无需权重',b['checks']['H04']['run'])+
               '这一组里有 40 个测试函数。'+groupjump('H04',True)+' 显示如何停到目标用例。执行 0、普通跳过 0、拒绝 1。'),
              ('运行原文档里的工具请求',cmd('原入口 · 固定模拟提供方',b['inputs'][0]['run'])+
               '核对两轮、一笔 bash 调用和一条对应的目录结果。模型提议由上游模拟，目录读取由 hax 实际执行。'+link('03',b['inputs'][0]['path'],'查原文提示')),
              ('让文件本身作证',cmd('原仓 Python 端到端脚本',b['inputs'][1]['run'])+
               '三例分别看工作目录中的文件内容、事件流、中断后新进程恢复。'+link('03','tests/e2e/test_oneshot.py#L204','第一例直接查内容')+'。'+
               link('03','tests/e2e/test_oneshot.py#L308','第二例只查文件存在')+'，再停在清理之前看字节。'),
              ('检查下一轮真正发出了什么','换用 '+href('#http','原仓 HTTP 提供方')+'。只有在第二次请求里核到相同调用号与结果，才能确认客户端发出了回填。')])+
        boxset(box('file-check','在删除临时文件前，实际写进去了什么？','原脚本 · pdb',
            cmd('同一原仓脚本，只观察状态',pdb_check)+
            '<p>两次构建均看到 '+code(r"b'marker42\n'")+'，两轮后为 complete。文件内容是调试时另查的事实。另一个 HTTP 回传场景使用 hello，两个输入分别举证。</p>')))

def first_d():
    b = records['34']
    return ('<p>先看一次错误观察。模型回复里的工具请求即使格式正确，也不能保证它的结果能放回上下文。这里把工具、观察构造、容量判断和最终提交逐步分开。</p>'+
        steps([('进入 Agent 的原 C 回归',cmd('在 A 构建后可单独复跑',b['checks']['D03']['run'])+
                '运行的是测试二进制。'+groupjump('D03',True)+' 中，一条无效图像观察让 fits 返回 −1。旧记录仍只有词元 42。'),
               ('看哪一步真的走到了','打开 '+linejump('34','34f0304')+' 和 '+linejump('34','34f0305')+
                '。整套测试里前者有命中，后者的选读行未命中。构造失败与预算不足要走不同路径。'),
               ('再查会话、提示与服务',cmd('独立复核状态及服务端','./tests/test_session_state\n./tests/test_prompt_prefix\n./ds4_test --server')+
                '用 '+groupjump('D12',True)+' 查看取消后谁持有任务，再用 '+groupjump('D15',True)+' 检查工具检查点怎样衔接后续提示。'),
               ('最后回到正式入口','从 '+href('#model','引擎打开位置')+' 判断能否继续。原应用需要兼容权重，测试二进制和 PTY 脚本各自有明确边界。')])+
        boxset(box('terminal','终端能画出来，就代表 Agent 能工作吗？','原仓 Python',
           cmd('先备好 pyte 和 wcwidth',b['inputs'][1]['run'])+
           '<p>B 环境通过三种工具格式，以及 20、40、80、120 列下的输入、重绘与提交。页脚记录 3 帧、453 字节。这里用的是 ds4_agent_test，尚无真实模型的工作轮。</p>')))

def h_replay():
    demo = next(v for v in records['replay']if v['回放']=='demo')
    t = ('<p>回放文件定义了模型说什么和请求什么。工具可以真的创建、修改和删除临时文件。只在不含真实资料的可丢弃环境中运行，先查看每份脚本。保留原仓根目录和脚本权限。</p>'+
       cmd('先看 demo · 在交互终端运行',demo['原仓交互'])+
       '<p>在提示符输入 '+code('go')+'，等待工具链结束。第一次走 7 轮，再输入一次 '+code('go')+'，走到第 9 轮。文件落在隔离环境的临时区，读回 52 字节。'+
       link('03','scripts/mock/demo.txt#L45-L52','核对原写入位置')+'。</p>'+
       numbers([('7','上游回放文件'),('33','人工输入动作'),('83 / 59','轮数 / 工具结果')])+
       '<p>两次核查的范围不同。A 各发一次输入，用来确认起点。B 从干净会话交互到文件末尾，按提示逐条发 go，后台任务等通知完成。启动时用 100 列，layout 在工具部分之后改 80 列。下表的完整数字取 B，包含首次输入。</p>')
    entries = []
    for x in records['replay']:
        name = x['回放']
        summary = code(name)+'<small>'+e(x['工具'])+'</small>'
        body = ('<p>'+link('03',x['上游'])+'　'+'　'.join(groupjump(k)for k in x['对应'].split())+'</p>'+
               '<p>'+e(x['观察'])+'</p>'+
               short_note('A 首次输入 '+x['首输入轮']+' 轮，'+x['首输入工具']+' 次工具。')+
               cmd('B · 启动交互，等待每轮收尾',x['原仓交互']))
        entries.append(box('replay-'+name,summary,x['完整输入']+' 次输入 · '+x['完整轮数']+' 轮 · '+x['调用']+' 笔',body))
    t += boxset(''.join(entries))
    rows = ''.join('<li>'+link('03',x['位置'],x['模式'])+'　'+x['字节']+' 字节 · '+x['换行']+' 次换行</li>' for x in records['streams'])
    t += boxset(box('streams','单独查输出的长短和节奏','8 种输出源',
        '<p>原脚本只生产输出。示例可在终端观察。模式名来自原脚本，binary 只重定向到隔离文件，piped 依赖支持行缓冲的 grep。</p>'+
        cmd('按上游模式运行','python3 scripts/stream_demo.py short')+'<ul>'+rows+'</ul>'))
    return t

def h_http():
    t = ('<p>两个终端都在同一个隔离环境、同一个项目根目录。用原仓的本地服务，目标只指向回环。先把 FRESH_TRACE 指向隔离临时区的一个新追踪文件。不要使用个人配置、真实业务消息或外部凭据。</p>'+
        cmd('终端一 · 启动上游工具回传情形','python3 scripts/mock_openai_server.py --mode tool-call')+
        cmd('终端二 · 确认端口为 47821 后运行',http_client)+
        '<p>第一轮有一笔 bash 提议。工具输出为 '+code(r'hello\n')+'。检查追踪时略过最初的模型发现，在第二次 POST 的消息中核对 '+code('role=tool')+'、'+code('tool_call_id=call_1')+' 与相同输出。</p>'+
        '<div class="od-focus"><p><strong>服务为什么会答对？</strong> '+link('03','scripts/mock_openai_server.py#L178-L191','查看原服务读取请求的地方')+
        '。它丢弃请求内容，按请求序号作答。这里证明客户端确实发送了工具结果，模型是否使用结果仍要另验。</p></div>')
    t += boxset(box('trace','从客户端到执行与结果的停点','12 处源码位置',
       '<p>按本次先后列第一次观察的位置。跨越多次调用，不能当作一条同时存在的调用栈。</p><ol>'+
       ''.join('<li>'+link('03',x['上游'],x['函数'])+'　'+e(x['含义'])+'</li>'for x in records['trace'])+'</ol>'))
    t += ('<h3>把请求次数和动作次数分开</h3><p>每换一个模式，先停止上一份服务，等待端口释放，再用新追踪文件运行同一客户端。A、B 各 40 次 POST，各有 7 次完成、7 次报错、1 次达到轮限。这些是故障注入后的应用结果。</p>'+
          '<p>'+href('#http-mid-args','mid-args')+' 缺参数时没有动作。'+href('#http-mid-tool','mid-tool')+' 四轮都给出了同一调用号，'+
          link('03','src/tools/bash_process.c#L99','在子进程处核对')+' 见四个不同进程。限制轮数能让程序停下，同一业务请求能否只生效一次仍缺接收端证据。</p>')
    rows = []
    for x in records['http']:
        body = ('<p>'+e(x['说明'])+'</p>'+tags([
          ('原模式',link('03',x['位置'])),('HTTP 状态',code(x['状态序列'])),
          ('模型轮 / 调用 / 不同调用号',' / '.join(e(x[k])for k in ['模型轮','调用','不同调用号'])),
          ('错误',code(x['错误'])if x['错误']else'')])+
          cmd('终端一 · 每种模式重新启动',x['服务端'])+href('#http','回到终端二的命令'))
        rows.append(box('http-'+x['模式'],code(x['模式'])+'<small>'+e(x['状态序列'])+'</small>',
                        x['应用结果']+' · 退出 '+x['退出码'],body))
    return t+boxset(''.join(rows))

def d_evidence():
    return ('<p>同一个文件里可能同时有产品实现和内嵌测试。先分清编译分支，再看入口实际调用什么。</p>'+
        tags([('Agent',link('34','tests/ds4_agent_test.c#L1446','默认测试入口')+'　'+link('34','ds4_agent.c#L8763','内嵌回归')+
               '。默认 24 处加内嵌 26 处。使用未识别参数也可能进入默认回归，不能用退出 0 证明命中了某个分支。'),
              ('服务端',link('34','tests/ds4_test.c#L7387','原 --server 入口')+' 调用内嵌服务测试。'+groupjump('D14',True)+' 可以检查停止串边界。'),
              ('会话',groupjump('D18',True)+' 查文字观察怎样重建。提示前缀的 4 处调用另列。'),
              ('评测',groupjump('D17',True)+' 先核提取器，再查原题库。共 92 道 core、50 道 hard，后者含 12 道 hard-smoke。题库能装载不等于模型做对了题。')])+
        cmd('检查提取器与题库','./ds4-eval --self-test-extractors\n./ds4-eval --validate-cases')+
        '<p>另查原仓 GPU 参数 CLI 的 92 项断言、7 份 Python 工具脚本的 62 项检查。两者都通过。前者检验参数约束，后者检验工具逻辑，均未运行 GPU 推理。</p>'+
        '<p>'+href('#case-D08','网页恢复')+' 只验证网页目标的建立与释放。'+href('#case-D05','近满窗口恢复')+' 必须进入真实工作轮，不能用无模型单测补记。</p>')

def d_model():
    t = ('<p>在这份提交中，读取到一个权重文件并不等于该引擎支持它。原生 Agent 和正式服务各尝试三份本地文件，六次都因缺少 '+code('deepseek4.block_count')+' 退出 1。这里只记录这三份文件与当前启动方式的组合。</p>'+
         '<p>一次调试核对到两条入口在模型读取处汇合。先看 '+link('34','ds4_agent.c#L14579','Agent 入口')+' 或 '+link('34','ds4_server.c#L16234','服务入口')+'，再看 '+
         ' → '.join(link('34',f'ds4.c#L{n}',f'ds4.c · {n}')for n in (79520,79654,8116,7367))+'。</p>'+
         '<p>近满脚本启动后结果为空。要得到有效结果，需有兼容权重、匹配的原生后端与资源，再分别验证压缩、真实工具结果、取消与断点后续接。</p>'+
         '<div class="od-focus"><p><strong>两仓能否直接串起来？</strong> '+link('03','docs/providers.md#L324-L333','hax 的原生 Chat 配置')+' 与 '+
         link('34','docs/SERVER.md#L26-L35','ds4 的服务路由')+' 有共同接口。尚未在同一次会话里观察到真实模型提议、宿主执行、再次请求与外部生效结果。互通保留 U。</p></div>'+
         '<p>对照 '+href('#d-stop','原服务续接脚本')+' 时还要注意，第二轮的工具结果由测试脚本给出。'+href('#d-zero','零权重协议脚本')+' 也需要符合布局的稀疏模型和后端支持。</p>')
    return t

def readback(i):
    return ('<p>在可丢弃的内存环境中，确认退出状态、工具产生的文件与预期一致，再停止应用、终端会话和本地监听。检查临时目录、会话与追踪文件。确认源文件未变后释放环境。不要清理个人目录，也不要公开真实请求内容。</p>'+
        ('<p>若回放未到最后一轮，先检查下一次人工输入、后台通知和脚本权限。若请求次数不符，检查上一次本地服务是否仍在运行、静默超时和重试上限是否相同。连接成功不表示这一轮有完整结果。</p>'if i=='03'else
         '<p>先看退出状态，再按顺序查构建分支、脚本依赖、模型元数据、可用后端、服务就绪与工作线程。少一项，就记录实际停止的位置。不要把帮助输出或缺权重时退出当作推理成功。</p>')+
        '<p>本次复演时重新建立用户目录和缓存，仅还原固定提交的原文件。运行前后 hax 的 502 份和 ds4 的 3,560 份原件指纹相符，释放前确认两个环境都无 TCP 监听。方法及限制见 '+href('original.html#method','复现记录')+'。</p>')

def guide(i, page, head, navlinks):
    h = i=='03'
    slug = names[i]
    first = 'H04' if h else 'D03'
    title = '一次工具调用，能查到哪一步？' if h else '工具执行后，结果写回了吗？'
    lead = ('用上游模拟提供方运行真实 hax。先核一次拒绝，再读回文件，最后检查下一次请求。' if h else
            '先跑原仓 CPU 前端，查清一次观察构造失败。再去找正式 Agent 与服务启动时还缺什么。')
    hero = head('<b>'+slug+'</b>　'+title,'第一篇　/　原仓实测　·　'+('01' if h else '02'),lead,
        links([href('#build','环境与构建','primary'),href('#first','第一次运行'),href('#case-'+first,first+' 断点'),
               href('#lines','查函数执行'),href(slug+'.html#features','按源码读')]))
    sections = [('build','准备两种构建',environment(i)),('first','第一次运行',first_h()if h else first_d()),
                ('groups',('14'if h else'18')+' 组原测试与断点',group_contents(i))]
    sections += ([('replay','跑完 7 份交互回放',h_replay()),('http','工具结果到了哪里',h_http())]if h else
                 [('frontend','分清三类入口',d_evidence()),('model','正式应用还缺什么',d_model())])
    sections += [('apps','原仓应用与脚本',input_contents(i)),('lines','按函数查执行行',line_contents(i)),
                 ('tests','反查原测试文件',test_contents(i)),('after','排错与清理',readback(i))]
    return page_block(i,''.join(sec(*x) for x in sections),[(k,label)for k,label,_ in sections],navlinks,page,hero,title)

def scenario_ref(key):
    if key=='无':
        return '当前无对应原仓入口'
    if key in topics:
        return href(('hax'if key[0]=='H'else'ds4')+'-original.html#case-'+key, key+' '+topics[key]['title'])
    for i,slug in names.items():
        for item in records[i]['inputs']:
            if item['key']==key:
                return href(slug+'-original.html#'+key,slug+' · '+item['title'])
    if key in {r['回放']for r in records['replay']}:
        return href('hax-original.html#replay-'+key,key)
    if key in {r['模式']for r in records['http']}:
        return href('hax-original.html#http-'+key,key)
    raise ValueError(key)

def scenarios():
    t = ('<p>沿用原来的 18 种联合情形。每条只指出能查到的局部事实，保留完整验收要补的证据。'
         '选择工具、业务幂等、业务对账、断点恢复、终态评测这五项目标仍待独立完成。</p>')
    rows = []
    for x in records['cases']:
        q = x['编号']
        content = '<p>'+e(x['结论'])+'</p>'+tags([
            ('从哪里查','　'.join(scenario_ref(k)for k in x['可查'].split())),
            ('相关目标','　'.join(href('gaps.html#gap-'+k,k) for k in x['掌握目标'].split())),
            ('回到工程',href('engineering.html#case-'+q[1:],'原联合验收条件'))])
        rows.append(box('joint-'+q[1:],e(q+'　'+x['问题']),'仍有缺口' if x['可查']=='无'else '可局部对照',content))
    return t+boxset(''.join(rows))+links([href('gaps.html#goals','五项目标'),href('gaps.html#coverage','112 项能力与技术缺口')])

def ledger(table):
    return (table(['范围','hax','ds4','两仓'],[
        ['深读函数','421','607','1,028'],['至少一行命中','409','408','817'],['选读净行','7,433','14,492','21,925'],
        ['正计数','5,150','5,312','10,462'],['零计数','508','5,672','6,180'],['无行计数','1,775','3,508','5,283'],
        ['首查 C 测试净行，另列','343','921','1,264']])+
        '<p>同一函数可能分成多段。以固定源码的文件和物理行号核对 1,059 段，逐行与编译器记录相交。B 完整执行指定套件后冻结，分别用 gcov 的 JSON 与文本输出复算。仅把该函数选读范围内至少一行大于零记作命中。</p>'+
        '<p>剩余 211 个函数中，209 个有计数位但没有正计数，另外 2 个没有行计数位。未记录、未走到、没有测试和测试失败是四种判断。选读函数即使有正计数，其分支和断言仍要逐条核对。</p>'+
        links([href('hax-original.html#lines','查 hax 421 个函数'),href('ds4-original.html#lines','查 ds4 607 个函数')])+
        '<h3>为什么选读行数没有变</h3><p>8.3C 的分母按自有产品文件归类。hax 36,905 行，ds4 143,631 行，合计 180,536 行。专门测试文件单列，产品文件内的条件测试仍在分母中。深读仍为 21,925 行，占该口径的 12.14%。</p>'+
        '<p>ds4 产品文件中另核到 '+link('34','ds4_agent.c#L8077-L8789','Agent 测试分支')+' 674 行、'+link('34','ds4_server.c#L16483-L23811','服务端测试分支')+
        ' 6,535 行，另有 416 行正向测试钩子。这些地址与 8.3C 深读选段均无交集。若只从 ds4 分母扣除前两类，比例由 10.09% 变为 10.62%。其余诊断、自检及条件代码仍须按构建判断。</p>'+
        '<p>30 个首查 C 测试函数的 1,264 行另列。D05、D08 为 Python 定位跨度，不混入 C 净行。不要将测试数、行计数或脚本通过数折成个人掌握率。</p>'+href('index.html#measure','回查原始分母与选段比例'))

def landing(page, head, navlinks, table):
    hero = head('一次工具调用，<b>怎么验</b>','第一篇　/　8.3D　·　原仓测试与应用',
        '先跟着上游用例走到一个真实断点，再看应用到底做了什么。用 C 读业务实现，用原仓 Python 驱动程序和观察结果。',
        links([href('hax-original.html#build','从 hax 开始 →','primary'),href('ds4-original.html#build','运行 ds4 前端'),href('#joint','查验收缺口'),href('#method','离线保存')]))
    choice = ('<div class="od-grid"><div><span class="od-badge">01　/　hax</span><h3>禁用工具为什么也会有结果？</h3>'
        '<p>先看拒绝计数，再用原程序读取目录、写入文件，核对下一次请求。无需模型权重。</p>'
        +href('hax-original.html','读 hax 原仓实测 →')+'<small>14 组业务断点 · 7 份回放 · 15 种 HTTP 情形</small></div>'
        '<div><span class="od-badge">02　/　ds4</span><h3>工具执行后，历史为何没变？</h3>'
        '<p>从一条无效图像观察进入，比较构造错误和容量不足。前端可独立回归，正式模型尚待验证。</p>'
        +href('ds4-original.html','读 ds4 原仓实测 →')+'<small>18 组功能 · 16 组业务断点 · 2 组有条件限制</small></div></div>'+
        '<p>两仓沿用 8.3C 的 32 组功能与选段。每组从上游测试回到产品入口，能看原断言、观察值、固定源码和仍缺的证据。这里没有新增应用或自写演示。</p>')
    first = steps([
        ('先认一个动作','读 '+href('hax.html#first-read','hax 的 100 行')+'，再按 '+href('hax-original.html#first','原仓命令')+' 跑一遍。不确定为何被拒绝时，查 '+href('hax-original.html#case-H04','H04 的执行、跳过和拒绝计数')+'。'),
        ('分清执行与回填','到 '+href('hax-original.html#file-check','文件清理前')+' 看实际字节，再到 '+href('hax-original.html#http','另一条 HTTP 回传链')+' 核请求。回复成功、文件变化和请求中有结果需要不同证据。'),
        ('换到另一种实现','读 '+href('ds4.html#first-ds4','ds4 的 113 行')+'，在 '+href('ds4-original.html#case-D03','D03')+' 停在 observation_fits，再查完整提交路径有没有执行。'),
        ('最后找证据断点','读 '+href('hax-original.html#http-mid-tool','同号四次动作')+'、'+href('ds4-original.html#case-D08','网页恢复与人工批准')+' 和 '+href('ds4-original.html#model','模型启动中止')+'。回到同一业务问题，能解释到哪一步就只记到哪一步。')])
    kinds = (table(['上游入口','实测所见','边界'],[
        [href('hax-original.html#tests','hax 原测试'),'三轮各 159 组成功','含 C、端到端和构建检查'],
        [href('hax-original.html#replay','交互回放'),'33 次人工输入、83 轮、59 笔工具结果','固定提议，真实本地工具'],
        [href('hax-original.html#http','HTTP 原服务'),'两次分别 40 个 POST','服务按次数作答'],
        [href('ds4-original.html#frontend','ds4 前端'),'Agent、服务、会话与提示回归通过','不含模型推理'],
        [href('ds4-original.html#model','正式客户端与服务'),'两入口各试三份权重，均在解析时停止','真实推理及两仓互通 U']])+
        '<p>用例文件、调用位置、一次应用运行和可验收的业务情形分别计。不能从文件数推算有多少套独立 Demo。上游 Python 仅用于原脚本、驱动与观察，核心实现继续读 C。</p>')
    method = ('<p>固定 '+project('03')+' 与 '+project('34')+'。只公开索引、命令与观察结果，源码和依赖按各自许可从上游取得。页面不执行命令。两份指南下载后可离线查阅与筛选，源码直达链接需要联网。</p>'+
        links([f'<a href="{slug}.html" download="{slug}.html">保存{label} ↓</a>'for slug,label in [('original','实测总览'),('hax-original',' hax 实测页'),('ds4-original',' ds4 实测页'),('hax',' hax 源码指南'),('ds4',' ds4 源码指南')]])+
        '<p>将这五个 HTML 文件保留原名并放在同一目录，测试、函数与深读指南之间可离线往返。其他专题另行保存。</p>'+
        '<p>A 和 B 使用两份独立解包的无盘 Linux 实验环境，仅开放回环。A 运行常规构建，B 用调试计数。hax 的三个批次分别采用三、一、二并发，按组名、状态与退出码归一后的摘要一致。ds4 走 CPU 路径。30 组 C 业务断点共核对 86 帧。另观察 Python 脚本，不计为 C 断点。</p>'+
        '<p>最后在新目录、全新家目录与缓存中重建两仓，复跑 hax 行动循环、三个端到端情形、目录请求，以及 ds4 前端、状态、提示、提取器和题库。两仓共 4,062 份原件指纹未变。实验材料清理后只留必要记录。</p>'+
        '<p>本轮为同一执行者的交叉复核。没有独立人员盲评，没有个人学习时长、陌生任务迁移或延迟复验数据。U 表示证据不足。真实模型、设备物理反馈、独立交付和个人掌握均不能由断点或行计数代替。</p>')
    sections = [('choose','从哪一个问题开始',choice),('start','从测试读回应用',first),('scope','什么已经跑过',kinds),
                ('numbers','选读代码走到了哪里',ledger(table)),('joint','18 种情形仍缺什么',scenarios()),('method','怎样复核',method)]
    nav = navlinks([(k,title)for k,title,_ in sections])+href('hax-original.html','hax 实测 →')+href('ds4-original.html','ds4 实测 →')+href('index.html','第一篇目录')
    return page('原仓测试与应用',hero,(nav,'<div class="od">'+''.join(sec(*row)for row in sections)+'</div>'),
                active='original',pager=href('index.html','← 第一篇')+href('hax-original.html','先跑 hax →'))

def pages(page, head, navlinks, table):
    result = {'part-1/original.html':landing(page,head,navlinks,table)}
    for i,slug in names.items():
        result['part-1/'+slug+'-original.html'] = guide(i,page,head,navlinks)
    return result
