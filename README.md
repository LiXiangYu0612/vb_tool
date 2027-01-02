# vb_tool

VastBase 数据库运维工具集，单文件 Bash 实现。

## 安装

```bash
git clone https://github.com/LiXiangYu0612/vb_tool.git
cd vb_tool
chmod +x vb_tool
```

将 `vb_tool` 加入 PATH 即可直接使用：

```bash
export PATH=/path/to/vb_tool:$PATH
```

> `vb_tool` 即全部功能，无外部依赖文件。

## 使用方法

```bash
vb_tool <command> [options]
```

查看完整帮助：

```bash
vb_tool --help
vb_tool list
```

## 全局选项

- `-P <port>`：所有连接数据库的命令均可用，指定实例端口（仅本次调用生效，等同临时设置 `PGPORT`；支持前置、尾置、粘连 `-P5433` 三种写法）。不带 `-P` 时连接当前 `$PGPORT` 环境变量指向的实例。
- 各命令支持 `-h` / `-help` / `--help` 查看帮助；`awr` 的子命令同样接受（打印 awr 总帮助）。

## 命令列表（节选）

| 命令 | 说明 |
|------|------|
| `as [pid]` | 显示活跃会话信息 |
| `asp <type> -b <begin> -e <end>` | 活跃会话概要分析 (cnt/event/waitchain/sql) |
| `se <event_name>` / `se -l [keyword]` | 等待事件知识库（oerr 风格）：输入事件名（支持缩写、部分匹配、带空格）回显事件全称、含义、源码级触发点、等待原因与解决方案；覆盖 417 个事件（LOCK/IO/STATUS/LWLOCK），纯离线 |
| `awr create` | 手动创建 AWR 单点快照（主库/备库均可，备库自动切换备库侧数据源） |
| `awr enable` / `awr disable` | 启停 cron 定时采样（间隔由 `awr config interval` 控制，默认 60 分钟） |
| `awr awrrpt begin <id> end <id>` | 生成两快照区间 AWR 报告 (HTML) |
| `awr awrdiff begin <a> end <b> begin <c> end <d>` | 两区间对比报告 |
| `awr awrdiff begin <x> end <y> baseline <id>` | 当前窗口 vs 基线对比（P1=基线参照，Δ=当前−基线） |
| `awr baseline begin <id> end <id>` | 登记基线：把两端点快照与窗口内的分钟采样日志复制为自包含副本（`awrs/<port>/baselines/<id>/`），不受自动清理影响；要求 begin < end 且两端同一 DB uptime |
| `awr baseline info` | 列出已登记基线（id/端点/窗口/创建时间/STATUS） |
| `awr baseline report <id>` | 生成基线窗口报告（同 awrrpt 链；默认名 `baseline_{db}_{b}_{e}.html`；SQL 文本自动回退主库共享库） |
| `awr baseline delete <id>` | 删除基线副本（主库无感知） |
| `awr topsql begin <id> end <id> [-m <dim>] [-n N]` | 屏幕输出区间 Top SQL（wdr_topsql 同款列；`-m` 可选 dbtime / cpu / io / plan / lreads / preads / memory / spill / calls / rows，默认 dbtime；`-n` 默认 10；不生成文件） |
| `awr event begin <id> end <id> [-E <event>]` | 屏幕输出 Top 等待事件（CPU 时间+事件按总等待排序前 5 行，wdr_event 风格；-E 只看指定事件，忽略大小写） |
| `awr summary begin <id> end <id>` | 屏幕输出单行负载概要（dbtime/aas/tps/iops/mbps/wal_mb/s 等 12 列，wdr_summary 风格；iops/mbps/wal 需快照含 file_iostat，老快照显示 '-'） |
| `awr tabstat begin <id> end <id> -d <db> -s <schema> -t <table>` | 屏幕输出单表区间扫描/DML 增量与存活/死元组（wdr_tabstat 风格，任意库的表均可） |
| `awr cpu begin <id> end <id>` | 屏幕输出区间**每分钟 CPU** 明细（busy/user/.../idle + r/b，awrrpt CPU per-minute detail 同源同列；需 `awr enable` 采样） |
| `awr io begin <id> end <id>` | 屏幕输出区间**每分钟每设备 IO** 明细（r/s w/s rB/s wB/s + r/w await，awrrpt Disk I/O per-minute detail 同源同列；空闲设备分钟隐藏） |
| `awr page begin <id> end <id>` | 屏幕输出区间**每分钟缺页/内存**明细（pgpgin/pgfault 等 + MemUsed/MemAvail + 水位，awrrpt Memory/Paging per-minute detail 同源同列） |
| `awr replstat begin <id> end <id>` | 屏幕输出区间**每分钟复制状态**（sent/write/flush/replay LSN + net/fsync/apply/total 字节 lag；全零健康分钟隐藏，awrrpt Replication Stat 同源同列） |
| `awr replslot begin <id> end <id>` | 屏幕输出区间**每分钟复制槽**样本（slot/type/active/restart_lsn 等，awrrpt Replication Slots 同源同列） |
| `awr replay begin <id> end <id>` | 屏幕输出区间**每分钟 WAL 回放**明细（**备库侧**：state/peer + sent/received/flush/replay LSN + 四段字节 lag + sync%/channel，awrrpt Wal Receiver 同源同列；每分钟全显不隐藏；主库无 walreceiver 显示提示） |
| `awr ltx begin <id> end <id>` | 屏幕输出区间长事务监控（每 5 分钟一行，awrrpt 同源同列） |
| `awr pagew begin <id> end <id>` | 屏幕输出区间 pagewriter 刷脏序列（每 5 分钟一行，需 `awr enable` 采样） |
| `awr sqlhist <sql_id> begin <id> end <id>` | 单条 SQL 在窗口内的逐区间执行历史 |
| `awr list [YYYY-MM-DD]` | 快照清单（snap_id 倒序，默认最新 30 条；指定日期列出全天） |
| `awr show` | 总览：运行状态 / 采样间隔 / 保留期 / 最老最新快照 |
| `awr delete until <time>` | 手动按时间清理快照 / 采样日志 / HTML 报告 |
| `awr config retention <days>` | 保留期（默认 8 天，0=永久；改小立即清理过期数据） |
| `awr config interval <min>` | 采样间隔（10-1440 分钟，默认 60；enabled 状态下改完即时生效） |
| `analyze_log` / `analyze_log_v2` | 数据库日志分析（v2 输出 HTML 报告） |
| `wdr_summary` / `wdr_topsql` / `wdr_tabstat` / `wdr_event` | WDR 报告数据提取分析 |
| `osw_netstat` | 解析 OSWbb oswnetstat 归档（v8/zzz/gz/批量） |
| `collect_log` | 收集集群或单节点日志 |
| `tps` / `tabstat` / `tabsize` / `sqlstat` | 性能与对象统计 |
| `lock_details` / `lockchain` | 锁等待分析 |
| `sqlhc` | SQL 健康检查（支持 .log/.csv 及其 .gz 压缩日志） |
| `vtop` | oratop 风格实时监控：主屏显示 OS 与数据库两块，15 个子屏（`s` 会话、`l` 长事务、`a` 负载速率、`e` 等待事件、`x` WAL、`r` 复制、`m` 内存、`t` TOPSQL、`k` 锁、`g` 线程栈、`d` iostat、`c` cpu、`v` vmstat、`n` net、`f` OS 内存），跨帧增量、阈值着色、终端能力自适应；`-I`/`-i`/`-O`/`-o` 主屏/子屏刷新间隔（秒）、`--once` 输出一帧、`--color` / `--no-color` / `--plain`（另认 `NO_COLOR`、`VB_TOOL_COLOR` 环境变量） |

完整命令见 `vb_tool list`。

## AWR 快照存储

默认 `~/.vb_tool/awrs/`（`VB_TOOL_HOME` 可覆盖），并按数据库端口分实例隔离：

```
~/.vb_tool/awrs/
└── <port>/                  # 按实例隔离（$PGPORT，默认 5432）
    ├── sequence             # snap_id 序列
    ├── retention            # 保留天数（默认 8，0=永久）
    ├── interval             # 采样间隔分钟（默认 60）
    ├── snap_<id>/           # 每快照: meta.json + os/ + db/*.csv
    ├── repl_<YYYYMMDD>.log  # pg_stat_replication 每分钟采样（主库侧）
    ├── slot_<YYYYMMDD>.log  # pg_replication_slots 每分钟采样（主库侧）
    ├── walrcv_<YYYYMMDD>.log # pg_stat_get_wal_receiver 每分钟采样（备库侧）
    └── os_<YYYYMMDD>.log    # OS 计数器每分钟采样（/proc，主备库都采）
```

> 快照按端口分目录存储，多实例可并行采样互不干扰；旧版扁平布局在首次运行时自动迁移。

## 依赖

- VastBase 数据库，且 PATH 中有 `psql` 客户端（工具直接调用 `psql`）
- Python 3（内嵌报告渲染等需要）
- 常用系统工具: `top`, `sar`, `iostat`, `pidstat`, `mpstat`, `vmstat`, `free`, `df`, `ip`, `ss`, `lsblk`, `dmesg`
- 部分命令另需: `pg_xlogdump`（xlogcom / relxlog）、`perf`（flamegraph）、`vb_ctl`（stack）、`watch`（net）
- 基础工具: bash 4.2+、`timeout`、`flock`、`awk`、`sed`、`gzip`

## 版本历史

| 版本 | 日期 | 要点 |
|------|------|------|
| v2.6.26 | 2026-12-31 | 修复 12-29/30 参数收紧引入的两处回归：`slow`/`tps` 重新接受完整时间戳（`YYYY-MM-DD HH:MM:SS`，命令行与交互式输入均可用，此前被误限制为仅日期）；单数位时间字段（如 `9:00`）重新被接受；`1230` 这类缺冒号形态与非法日期仍然拒绝，结束早于开始仍返回 2。 |
| v2.6.25 | 2026-12-30 | 参数值校验（第二轮）：日期必须是真实日历日期且结束不早于开始；`-n 0`、非数字或超出 bigint 的 ID 被拒；`osw` 的间隔和时长有上下限（1–86400 / 1–604800 秒）；`<命令> -h <多余参数>` 与 `<命令> help <多余参数>` 一律拒绝并打印 help。超长数字不再绕过范围判断（bash 4.2 上 20 位的数原先能通过每一处上限检查，例如 `osw 1 <20 位数>` 会真的开始采集）。`st` 只按表名模糊匹配、不再支持 `schema.table` 写法，`st`/`sp` 的模糊匹配不区分大小写；`sqlpatch` 在语句被拒绝或连不上库时返回非 0。退出码约定：用法错误返回 2 并打印 help，数据/环境错误返回 1。另修：`awr config interval` 不再把 AWR 采样的 crontab 指向当前运行的脚本副本；`recover_table` 结束时报告恢复出的行数。 |
| v2.6.24 | 2026-12-28 | `sqlstat` / `slow` / `sqlhc` 所有计算 `plan_hash_value` 的地方（10 处表达式、4 条 SQL）在原有 3 层归一化之外新增两条分区算子模糊规则：`Iterations:` 行数字→`N`、`Selected Partitions:` 行内容→`N`（`gm` 多行）；同一语句因日期常量不同而裁剪到不同分区时不再被算成多个计划。tidwatch 输出完整 `state=R (running)`/`D (disk sleep)` 文本；单次内核栈读取失败不再永久关闭后续栈采集（下一拍重试）。内嵌 iodiag 升级 v1.5.12：capture incomplete 下 Stuck I/O 章节标 provisional（Waiting 为 Q 到 trace 结束的年龄，非实测延迟），全局/多设备 QD 同样排除 pending；线程表列头改 TID 并说明按线程口径；线程 proc 文件走 `/proc/<tgid>/task/<tid>/`。 同日修订（12-29 审计）：参数与退出码整治——用法错误统一 rc=2 并打印该命令 help、数据/环境错误 rc=1；20 余个命令不再静默忽略多余参数（如 `as -Z`、`sp -Z`、`index_check -d db xyz`、`wdr_event xyz`、`collect_log self -n abc`），`stack help` / `collect_log help` 等不再被当作参数执行；`slow` / `tps` 支持命令行 `-b/-e`（`slow` 另有 `-n`），此前传入的值被静默丢弃；`st` 新增 `<schema>.<table>` 精确匹配；`sp`/`st` 查不到对象时提示并 rc=1；`recover_table` 增加防护（拒绝系统 schema、表不存在、非普通表、备库；`VB_RECOVER_FORCE=1` 仅越过 schema 检查）；`flamegraph` 参数校验先于目录创建，失败不再遗留空目录。 |
| v2.6.23 | 2026-12-28 | tidwatch 标明线程/进程口径：输出文件头写明观测对象是进程主线程还是某个工作线程（`# target: thread <TID> of process <TGID> (...)`）；每行 I/O 列改名 `thread-io r=… w=…`，summary 的 `IO:` 改为 `thread IO (/proc/<tgid>/task/<tid>/io, this thread only)`，与 v2.6.21 之前的进程级汇总日志可区分；帮助按当前实际输出重写。 |
| v2.6.22 | 2026-12-28 | analyze_log_v2 内嵌脚本更新（v24.1 修订）：`-j/--jobs` 默认值由“自动（CPU 一半、至少 4）”改为 **默认 1 不并行**，并支持 `-j auto`（CPU 核数一半，向上取整至少 1）；`--sqlhc-workers`/`--aggregate-workers` 未指定时沿用 `-j`；参数解析函数集中前置；帮助同步更新。 |
| v2.6.21 | 2026-12-28 | tidwatch 修复线程级 I/O 口径：`/proc/<tid>/io` 是线程组共享的进程级汇总（同进程所有线程读数相同），改读 `/proc/<tgid>/task/<tid>/io`，`r=`/`w=`/`rd/s` 与 summary 的 IO 现在是该线程自己的数据；status/wchan/stack/comm/delay 同步走 task 路径。 |
| v2.6.20 | 2026-12-27 | analyze_log_v2 内嵌脚本升级 v23.0 → v24.1：新增 `--sqlhc-workers`、`--aggregate-workers`、`--worker-tasks`、`--progress-interval`、`--no-db-probe`（离线模式）、`--no-special-events`、`--sqlhc-download gzip\|plain`、`--payload-decode eager\|lazy`、`--payload-decompress pako\|native`、`--detail-dom full\|paged`、`--random-sampling block\|byte`、`--no-static-minify`；帮助同步更新。 |
| v2.6.19 | 2026-12-25 | awr 修复：`awr enable -D` 后 datadir 迁移 exclusive flock 泄漏导致 auto-purge 报 `integer expression expected`/空计数；purge 锁释放与计数校验补齐（enable/delete/retention 全路径）；内嵌 iodiag 更新 v1.5.11（capture-incomplete 下 pending 不再虚增 QD、抑制假 Queue depth/backlog 告警；新增 Device-mapper Topology 输出 dm 父子关系）；`sqlpatch` 新增 `abort` 动作（`vb_tool sqlpatch abort -d <db> -s <id>`，补丁名 `patch_abort_<id>`，描述固定 `abort sql patch by vb_tool`，SQL 隔离/应急拦截）；`tidwatch` 修复 D-run frozen 覆盖/百分比分母/`-d 0`/IO 窗口/stack 告警/表头等逻辑问题，新增并发 `perf sched_switch` 统计短 D 次数（R/S/D 分布、D/s、峰值）并仅输出到 output 文件、屏幕只保留开始/完成状态。 |
| v2.6.18 | 2026-12-22 | flamegraph：默认改回帧指针采集（`perf record -g`，不依赖 `.eh_frame`），默认只输出单个 SVG；新增 `-c` 输出 `svg + script.txt + report.txt` 三件套 tar.gz；修复 `perf script -F` 字段含 `cpu` 在 `-p`/`-t` 下必然失败并静默回退的问题；`-p`/`-t`/`-a` 三选一（指定进程/线程时不再带 `-a`）；自动检查栈质量，帧指针栈不完整时自动换 dwarf 重采，仍低质量则告警并保留 `perf.data`；`se` 模糊匹配少于 50 条时全部列出（原来只列前 25 条）。 |
| v2.6.17 | 2026-12-19 | analyze_log_v2 内嵌脚本升级到 v23.0（analyze_log_v21 / v22.3，11297 行 → 15994 行）：新增 `--fast [full|random]` 快速内存模式（多进程解析 + 内存归并，不创建缓存/临时文件；不带值默认 random 随机抽取日志块窗口，full 为全量解析）与 `--sample-windows <N>`（random 模式每文件随机窗口数，默认 1）；`analyze_log_v2 -help` 同步 |
| v2.6.16 | 2026-12-17 | sqltext/sqlhc：日志行头按实例的 `log_line_prefix` 匹配。此前 `log_line_prefix` 不含 `%u` 或 `%d`（如标准配置值 `'%m %c %d %p %a %x %n %e '`）时直接报 `missing %u` 退出，外层显示 `failed to parse log for unique_id=…`；现在任意前缀都能匹配，前缀里没有的字段记为 unknown。日志行的形态与当前前缀不一致时（改过 `log_line_prefix` 之后查改之前写的日志，或日志来自配置不同的节点），再按安装默认值 `'%m %r %d %u [%x] [%p]'` 与标准配置值两种形态匹配；当前前缀取到的库名/用户名不是标识符形态（如 `[0]`、IP、会话 ID）而官方形态能对上时，采用官方形态的结果；都对不上时只按行首时间戳和其后的级别标记（连同内核追加的 `[模块]`）认定行头，不把后面的日志并入上一条语句。同时：中文 locale 的级别名（日志/错误/警告/致命错误/系统崩溃/调试/信息/注意/详细信息）识别为行头；补齐 `%a`（应用名可含空格）、`%S`、`%T` 占位符，`%s` 按会话启动时间形态匹配；`%m` 时间戳后的时区词改为最后匹配，`%m %u %d` 这类前缀不再把库名/用户名取串位。安装默认前缀下的输出与 v2.6.15 一致。 |
| v2.6.15 | 2026-12-14 | 内嵌 iodiag 升级到 **v1.5.8**：窗口起点裁剪（不再把采集启动前排队的 I/O 计入速率分子与热图）；投递延迟估计改为需 5ms 内双样本佐证；区间热图按事件时钟统一 lag 精确分桶并补行标与 `/s` 单位；离线重放锚点改为 dump 最早时间戳（`dump_first_event_at`），消除乱序读端启动导致的 4~7% 重放偏低；内核侧聚合窗口对齐分析窗关闭点；无计数器设备判定改读 `/sys/block/<dev>/queue/iostats`；统一磁盘容量显示并修正 `CAPTURE INCOMPLETE` 尾注触发条件。 |
| v2.6.14 | 2026-12-13 | 内嵌 iodiag 升级到 **v1.5.7**：分析窗末端改按最小投递延迟映射（窗口不再早 0.17s，live 与 analyze 完全一致）；合并请求的请求头 Q 丢失时完成不再计 0 个 I/O；无完成计数器设备（loop/ram）不再误判双记账；报告去冗余（无 stage 采集时 I/O Path 折叠为一张表、Stage 表省略、Evidence Quality 指路 CAPTURE INCOMPLETE，单设备 260→203 行）。 |
| v2.6.13 | 2026-12-12 | 内嵌 iodiag 升级到 **v1.5.6**（第二轮全树审计 24 条修复 + 五轮复核 + 多环境 fio 对账）：采集窗口止于实际停止点（速率/QD/挂死判定同窗）；坏页跳过计数不再中止采集；live 老化改用事件时钟；完成配对限定覆盖窗；每 CPU 时钟校正贯通 block/kprobe 文本路径；drain/快照/负延迟计数修正；compare 的 caveat 与 LOWER BOUNDS 分离；**XFS 挂载规则按内核源码对齐**（裸值=字节、默认 32k/8、remount 改 logbufs/logbsize/allocsize/sunit/swidth/largeio 返回成功但不生效、inode64 remount 需带设备）。 |
| v2.6.12 | 2026-12-10 | 两处修复。**vtop**：主屏与 XLOG 子页的 `cbm_tracked_lsn` 改用与 `xloghc` 相同的按段公式——现场报障 `pg_cbm_tracked_location()` 返回 `00003D7B/B05A0E30` 而页面显示 `1D7B/B05A0E30`；旧写法依赖字符串字面量里的反斜杠捕获组替换。其余 LSN 字段不变，多环境实测与 `xloghc` 逐字段一致。**awr**：全部 27 处 `\copy` 改为以 `WITH CSV HEADER;` 结尾——PSU13 之前的 G100 2.2.10 vsql 客户端解析以 HEADER 结尾的 `\copy` 时段错误；带不带分号采集文件逐字节相同，全部 awr 子命令输出不变。12-10 修订（不升版）：内嵌 iodiag 升级到 **v1.5.5**——采集流水线审计（32 核主机 16 jobs×QD32 纯读 18.7k IOPS）：读端不再等 dump recorder 互斥锁（异步入队、溢出计数并披露），归并器 flush 期间每发一条收一条入口事件，回退事件不再插队（旧版会重复发 in-flight 事件并丢失回退事件），入口 32768→262144；同机同负载交替 A/B：旧版 16.2k-18.5k IOPS 丢 4.1-4.7 万事件，新版 7/7 次零丢。百分位样本下限按最近秩定义推导（不再裸 300/1000）；采集丢失口径（关联器丢弃、未读积压判定）全出口一致，独立复核的两处判定缺陷已修。同日晚全面复查修订（仍不升版）：挂死/簇状判定改用事件钟窗末（事件钟领先墙钟的主机上旧版把真挂死判成 in-flight）、区间热图按单层计数（多路径采集不再 2x）、flush 期间回退事件改为有序插入（追加会让该源队列乱序）、compare/簇状注记/精确层百分位措辞与渲染一致、文本回退 correlator 原始时钟校正；112 diffgate 复跑 PASS=16，载荷再换。同日晚二次加固（仍不升版）：dump recorder Close 先等在途页再判定 writer（契约外的静默 dump 丢失窗口）、capture closer 在读端早退时不再晚写下一轮全局、关联器入口 65536→262144（14-17k IOPS 突发实测，5/5 次零丢）；112 受控 e2e trace rc=0、主流零丢、84MB dump analyze 9.4s。同日晚第三轮收口（仍不升版）：raw closer 被 join 且读端早退优先于 ctx、精确层覆盖阈值收敛为单一具名常量（不再三处裸 95）、diffgate 改按整节提取 fio 行（原 -A6 在忙主机上漏行产生假 WARN）；复跑发版门 FAIL=0。同日晚第四轮（blktrace 同窗对拍后，仍不升版）：stale floor 改按原始内核钟比较（墙钟在事件钟领先的主机上失效，会导致窗前回放不被丢弃、边界 I/O 误报 stuck）；窗前 pending 单独归为边界并披露（不进 hang 判定）；4.x+ 内核设 overwrite=0 使溢出丢事件进入 overrun 计数，3.10 无此旋钮的限制在启动时披露。同窗四源对拍（fio/diskstats/blktrace 独立解析/iodiag）：D2C P50 349 vs 346us、P99 745 vs 698us、Max 均 12.81ms；发版门 PASS=16 FAIL=0。12-11 凌晨修订（不升版）：内嵌 iodiag v1.5.5 全面复查——①事件时间以 tracefs ring 自身时钟为唯一参考（与 /proc/uptime 双向漂移的主机上事件时间不再偏差数十秒到数分钟，陈旧事件地板同源；前一版载荷以 uptime 为地板，在事件钟落后 uptime 的长运行虚拟机上会丢弃全部实时事件，此版已修）；②启动序列改为"选时钟→清空 ring→按统计校验→再使能事件"，并按逆生命周期顺序使能（清除 ring 不再发生在事件已流入之后；读 ring 文本会让记录停摆）；③快照回退读端的读耗时计为丢失源披露，计数对账新增"静默丢失"判词并改按分析窗口内的设备计数对账；④延迟表头标明样本基数，进程表与寻道剖面注明口径，内核侧 max 标明为下界；无字节码的架构不再进入系统调用；⑤报告披露 iodiag 自身 CPU 开销；新增诊断开关 IODIAG_NO_KERNELSIDE、IODIAG_PPROF、IODIAG_READER=snapshot。 |
| v2.6.11 | 2026-12-09 | 内嵌 iodiag 升级到 **v1.5.3**（十二轮 112 实机验证后的两笔修复）：内核侧聚合分派对齐文档承诺链——eBPF 可用的内核（el7 -1160* backport / 4.x+）上真 eBPF 优先于已加载的 kmod（跳过已加载模块时 stderr 披露"module present but not preferred"，eBPF 运行时加载失败自动回退 kmod）；此前一块残留的 kmod 会让 -1160 主机静默降级。kernel-side 段五方向全 0 而 tracefs 有事件时打 WARNING（异内核族 struct 偏移失配形态）而非静默空表。十二轮验证：112 bs=8k QD1-256 IOPS 差 ≤4.9%、回环 0.0%、blktrace 同窗对拍（blktrace relay 高负载丢 19-45% 而 iodiag 零丢）、eBPF 真后端 N/请求比=合并率自洽、inflight 静息归零。12-09 修订（不升版）：内嵌 iodiag 升级到 **v1.5.4**——生产采集审计（86 盘 128 核现场，130MB dump 全量重放 10 设备抽查 IOPS 差 ≤0.3%）修复 fsync 脏页等待栈归因（原分类 unknown）；宽主机报告冗余折叠（原 66% 篇幅为每盘重复行：wbt/iosched 按值分组、within 口径的 counter-check 折叠成计数行而异常逐条保留、0% 顺序的 seek 行折叠、Stage 表 D->C 等于 Total 时打标记、trace 级采集警告跨 mpath 章节只出一次），重放 1139→678 行；含 v1.5.3 零计数披露的复核返工（kmod 后端保留 devs= CAUTION、JSON 增 zero_with_events）。netdiag 保持 v1.2.10 |
| v2.6.10 | 2026-12-08 | 内嵌 iodiag 升级到 **v1.5.2**（八~十一轮审计+复核+实机矩阵战役，44 提交）：snapshot 回退读端固定宽限且不再把 ring 占用当丢失（此前 -d 2 实跑 10.2s、干净采集报 14191 假 UNREAD）；ring_unread 全面降为软标记——簇状证据删除只认硬丢失计数器，全部出口措辞改"读者积压或窗外尾巴不可区分"；text-pipe 读端接入同一排空契约、二次信号退出恢复 tracefs 全局态（实例惰性+下次运行自愈）；fstrim/flush-only 窗口不再伪造 Stall run（discard/flush 完成列入计数，无列内核带 caveat 披露）；kmsg 分类重建（网卡 link 行不再是 FC 存储证据、EH 软关键词需存储上下文、libata/md/jbd2/块层归位）；mpath 判层与 skew 分类器改事件钟锚（钟斜主机不再丢 queue_if_no_path 证据）；12-05 flush 双记账挂账闭案=3.10 每 fsync 执行 FLUSH+WRITE-FUA 两条设备命令非双记账，对账行按 flush 轴点名；报告可信度批（延迟色按行配对类阈值、Util% 未测侧显 n/a、共享标题保留占位符、建议不再教 remount 挂载期选项、列宽/热图/TB 单位）；健壮性批（auto ring 预算 1/8-RAM 闸、起始清空校验、CLOCK_MONOTONIC dmesg 基准、5 万对抗输入零 panic 装甲）。204 实机矩阵验证：8 种 fio 形态×blktrace/btt/diskstats 同窗四源对拍，全部 counter-check 闭环，blktrace 在高事件率丢 19-45% 而 iodiag 零丢。netdiag 保持 v1.2.10 |
| v2.6.9 | 2026-12-04 | sqltext/sqlhc：支持 lc_messages=zh_CN.UTF-8 的中文慢日志（中文日期/时长/语句/参数格式解析）。12-06 修订（不升版）：内嵌 iodiag 升级到 **v1.4.1**（准确性/披露版）——多枪完成的合并请求按请求余量配对（IOPS/字节/延迟不再错记、无幻影 stuck）；损坏 dump 从下一条记录 magic 重同步并披露跳过字节/恢复条数；exact 层 block/kprobe 单收件箱保序（嵌套 dm/物理层不再互换延迟），>500ms 慢 IO 保留在统计内，空闲源不再冻结排序窗；drain 期新发起的 IO 不再计入速率（live/analyze 同口径，Ctrl-C 早停与空闲头精确收口）；QD 时间加权积分补到窗末并把在途 pending 计入均值；JSON 报告新增 capture_loss/run_meta（内存阀/dm 拓扑/采集后端/陈旧 filter 清扫/Q-only/跨层去重/输入重同步）；aged 挂死证据与判层结论计入 verdict/Overview/JSON（不再 ERROR 与 HEALTHY 并存）；-level 只过滤渲染（隐藏发现仍进 verdict，OK* 图例）；Seq/Rand 分类忽略 flush/discard 位置（WAL+fsync 流不再整条判 Random）；MergeRate/TopSlow/阶段 All 集合/QD armed 余量/mount 分区校验/厂商 RAID 工具门控与记忆化/虚拟性 slave 继承/小 IO 含 DoneBytes 等口径修正；mm 设备参数（8,0/8,1）与符号链接归一化恢复。netdiag 保持 v1.2.10 |
| v2.6.9 | 2026-12-07 | analyze_log_v2 内嵌脚本升至 v22.3：并行解析（-j/--jobs，默认 4，范围 1..16，流式缓存聚合）、--tempdir 临时目录、--keep-temp 保留临时文件、--max-merge-mb PSS 峰值告警阈值；iodiag v1.5.0：内核侧聚合三后端分级——真 eBPF（el7 -1160 RHEL backport 及 4.x+，内嵌双架构字节码零工具链依赖）、kmod 备胎（无 backport 的 el7）、tracefs 兜底；bio 层口径与 request 层口径披露、interval 逐区间 kernel-side 行、时钟斜守卫、僵尸事件自愈清扫；fio/blktrace/fio 四路对拍收敛（C-D 0.5%）；六轮独立审计全清。12-07 晚修订（不升版）：内嵌 iodiag 升级到 **v1.5.1**——第七轮全仓审计 18 项全修（MergeRate 报告路剔除 discard 合并、kmod inflight 解析修复、厂商 CLI 仅物理 SCSI 门控、报告装配内存 4×→3×、analyze JSON 保留 capture_backend 等）+ 独立对抗复核 2 修 + ppc64le 构建阻断修复（Utsmaine 类型可移植）；112 真机 fio 红绿对拍。netdiag 保持 v1.2.10 |
| v2.6.8 | 2026-12-02 | iodiag v1.3.9：Evidence Quality 区分有无 capture sidecar——老 dump 明说无进程状态/wchan/内核日志且 overrun 未记录（丢事件只能靠成簇推断）；新 dump 使用 sidecar 的进程状态/内核日志，并标注 2s/pending>5s 采样与最长 D 下界。netdiag 保持 v1.2.10。；同日修订：sidecar 复核四项修复——sampler 等待改用独立 done channel（消除 buildSidecar/ownersMid 并发读 map 的 fatal 风险）、D 段在 PID 掉出 stale 集合时收口（8s 等待不再外推成 50s）、内核日志改印最近 100 行并标注省略、无 PID 样本也显示 sidecar 内核日志；12-03 修订（不升版）：iodiag v1.3.14——采集完整性：私有 instance 改用 trace_pipe 流式读（O(新增事件)，204 同栈实测 1.6k→39k IOPS 默认缓冲无 overrun）、block 事件内核设备过滤（dev_t 数值语法）、-buffer-kb 可调 ring、overrun 按秒/CPU 归属写入 sidecar、报告顶部 CAPTURE INCOMPLETE 横幅+丢事件时间线，判层 WARN 不受 -level 过滤；bio_complete 采集、request/bio C 区分、连续 D 等保持。netdiag 保持 v1.2.10 |
| v2.6.7 | 2026-12-02 | iodiag v1.3.7：栈/D 状态归因——函数名级通用等待分类（queue_frozen/io_throttle/reclaim/page_io_or_lock/xfs/page_cache_read_ambiguous/scheduler/unknown，wchan=0 时回退看栈；覆盖 3.10 的 __lock_page_killable/do_generic_file_read/generic_file_aio_read*、__folio_lock、.constprop 后缀；scheduler 仅整栈调度帧，mutex/rwsem 不再误标）；修 parseStack 旧 bug（按地址 '>' 截断留下 '] ' 前缀，分类器此前永远匹配不上）；新增 capture sidecar——live trace 每 2s 记录 pending>5s 的 PID 状态/vcsw/最长 D/等待类，连同本次 instance 的 overrun 与窗口内核日志写入 <dump>.meta.json，analyze 自动加载并输出 Capture Sidecar 与内核日志片段；Evidence Quality 章节明示 analyze 盲区、丢事件时指标只是下界、Q-only 未做下游配对（workqueue 目标不能靠 PID 区分）、仅 D->C 的阶段缺失、窗口短于 30s 超时、Q/G/I pending 不产生挂死结论；overrun 只报本次 instance 并入口清零。netdiag v1.2.10：nstat 重传率分母改用 data_segs_out（旧 segs_out 含纯 ACK，ACK 密集的 DB 连接系统性低报）、重传 abnormal 加最小样本门（<1000 段或 <10 次改标 small sample）、rtt/retx 列宽动态化；RTT jitter/spike 加绝对门限、spike 时刻改用 RTTTimes。 |
| v2.6.6 | 2026-12-02 | iodiag v1.3.4：合并请求"孤儿偷完成"修复（bio 合并成请求后 I/D/C 的 key 变为请求尺寸，孤儿会话偷走完成匹配，真 bio 永久 pending——健康盘 20s 窗口曾产 345 条幻影 stuck，且延迟分布系统性偏低；修复后幻影归零，IOPS×窗口与 /proc/diskstats 独立对账闭合）；完成配对按操作类隔离（discard/write-zeroes 不与写互配，对齐内核 blk-merge 的 req_op 闸门）；完成兜底不再绕过类检查；Resubmit 计数按设备拆分（多路径每盘不再重复显示全组总和）。netdiag v1.2.5→v1.2.6：duplicate-ACK 判定与丢包证据链统一口径（ack+窗口成对比较，窗口更新与零窗口应答不再误报为丢包 ERROR）；DCCP/UDPLite 不再误入 UDP 协议桶。双工具真机端到端独立对账（包计数=tcpdump、完成数=diskstats）首次纳入发版验证。同日载荷刷新：iodiag v1.3.6（bio-DM 层 Q-only 队列深度幻影、跨层去重误删真挂起、拆分父 Q 伪 stuck、容量下界被 flush sector=-1 污染（8.6EB）全部修复；捕获丢失按“多盘同瞬”聚合成报告级注记；Devices Overview 增加 QD n/a、Avg/RdAvg/WrAvg 与盘号列；Stage Latency 改为每设备一行的紧凑矩阵（每阶段 Avg/P50/P99/Max + Total + Dominant 占比，列宽与单元内子值按数据动态对齐）；Completion-not-observed 处置改为先判“成簇=抓取丢失/孤立=真慢 IO”，iostat 降为窗口外持久性核对；live trace 抓 trace 前 1 小时内核日志并按 I/O 相关层过滤）。netdiag v1.2.10（RTT jitter/spike 增加绝对门限，避免 loopback/快路径的中位数失真误报；spike 时刻改用 RTTTimes，修正与 Packets 下标错位；nstat 重传率分母改用 data_segs_out——旧分母 segs_out 含纯 ACK，ACK 密集的 DB 连接会系统性低报重传率；rtt/retx 列宽改为按本次数据动态取，"/" 后不再留大段空格，长 (n/m) 也不会顶歪 lost；重传 abnormal 追加最小样本门——≥1000 个数据段且 ≥10 个重传才标，6/411 这类小基数不再定性，改标 small sample（可见但不叫异常））。 |
| v2.6.5 | 2026-12-01 | iodiag v1.3.3：判盘/采集口径批量修复——移除 %util 判盘（判盘只看 await+IOPS，报表 Util% 取消阈值染色）、ReadPct 两处口径（merged/discard 不再混入）、RWBS 的 discard 与 W/R 按内核 fill_rwbs 互斥、live trace FUA 规范化（FUA 不再算 flush）、读写延迟分布排除 discard/flush、queue_depth 改时间加权、stall 关联仅认存储层日志、停止补拍尾样本防假 stall、rotational 读取失败不再默认 SSD、drain 与 DrainGrace 对齐。netdiag v1.2.5：TWKilled 阈值源码定论（TWKilled≥1 不再单独出声，churn=TW+TWKilled 且门槛按现场 tcp_max_tw_buckets 动态推导）、BDP 逐方向、重传区间表重写（补洞首见段不再误判重传）、nextSeq 单调、MSS 取双向最小、TopClients 先聚合后截断、文本 UDP/flag 字母补全、RST/dupACK/零窗口按内核源码收口、TLS alert 级别/偏移修正（close_notify 不再报握手失败）、ss retrans 取累计段。vb_tool：asp -b/-e 归一（NBSP/CR）并前置校验（无效日期不再输出表头）、waitchain 表头去重、collect_log 同款归一；tidwatch 增加 TID 复用守卫（starttime 变化即停）。 |
| v2.6.4 | 2026-12-01 | iodiag v1.3.1：漂移校准修复重发（v2.6.3 载荷冻结在方向修正之前，长 uptime 生产机 LIVE 事件被算老 2×drift 全灭于地板线——本版含方向修正+地板固定+生产数字符号级回归用例）；Host IO Environment 补盘身份行（rot/sched/model/queue_depth/nr_requests/write_cache/hw_sector_size，分区取父盘）+ await 判慢线提示；输出全英文。netdiag v1.2.4：连接状态/监听队列/conntrack 首尾快照（start→end+增量）；nstat Findings 阈值机制化（必须为零项 ≥1 出声，TW/重传/RST 按速率/占比门限）；snmp6 解析+IP 重组失败/出向分片失败 Findings；capture 报告补 Kernel Findings；输出全英文。tidwatch：真实 IO 等待取自 delay accounting（估算值降为回退）、/proc/<tid>/io 吞吐自动采样 |
| v2.6.3 | 2026-11-30 | iodiag v1.3.0：stuck I/O 诊断附 D 线程归属（进程名+wchan，如 rq_qos_wait=IO 限流、folio_wait_bit=等页 IO、shrink_node=内存回收——D 状态卡在哪一层直接指认，此前仅 DM 判层路径有此能力）；trace 时钟漂移校准（长 uptime 机器活事件被误杀修复）；-i 默认 5s。netdiag v1.2.3：新增 nstat 子命令——纯内核计数器窗口增量诊断（不抓包、免 root，分组人话解读+处置建议，报告落 /tmp/netdiag_nstat_*.txt）；报告格式修复+按类型汇总+两级折叠+nstat 交叉印证 |
| v2.6.2 | 2026-11-30 | 内嵌载荷更新：iodiag v1.2.9 + netdiag v1.2.2（采集与数值口径专项审计修复）。iodiag：split 泄漏修复（block_split tracepoint 补开，队列深度记账不再下漂，父会话收缩为第一片不再假挂死）、merge 字节计入吞吐（50% 合并率下 BW 不再低报约 2 倍，IOPS 保持请求级）、diskstats await 分母改 completed、同 key 重提交折叠计数上报、DMQueued 时龄门槛、discard 独立归类。netdiag：流重组按 seq 去重（重传段不再重复拼流，响应重传时 HTTP 交互不再翻倍）、`-v` 文本 ipLen 修正；http_script 测试件服务端 seq 修正为真实 TCP 语义 |
| v2.6.1 | 2026-11-29 | 内嵌载荷更新：iodiag v1.2.8 + netdiag v1.2.1（两轮独立审计修复）。iodiag：参数缺值/非法值/未知选项显式报错，`-flag=value`/`--flag`/`-V`，报告文件去 ANSI、多设备同秒不覆盖、区间模式累计全部 sessions/events、全挂死（pending>0）仍出报告、单慢路径判层修正与证据窗口前移、`/dev/mapper` 与 major,minor 自动展开 DM、compare 的 Write BW/%/报告校验修复。netdiag：子命令与选项任意顺序、`--` 终止符、0 包不再输出"流量正常"、`-level` 全过滤留痕、SYN-ACK/MidStream 方向与会话状态修复、ICMPv6 echo 配对、重传不再误报 seq 间隙、SACK/窗口缩放、JSON 含 nstat 增量、验活脚本恢复 50/50。`iodiag analyze|compare` 与 `netdiag analyze` 不再要求 root（仅 trace/capture 需要） |
| v2.6.0 | 2026-11-28 | 新工具集成版：iodiag（块设备 IO 延迟分析器，v1.2.4）与 netdiag（网络抓包分析器，v1.2.0）以双架构二进制（x86_64 + aarch64）嵌入 vb_tool 单文件，按 uname -m 自动选择，首次使用解压到 ~/.vb_tool/.cache/ 后直用；vb_tool iodiag trace /dev/dm-0 自动展开多路径拓扑并含层判决分析（链路侧 vs 阵列侧 vs dm 排队）；vb_tool netdiag capture -i eth0 一条命令完成抓包+分析（tcpdump 标准选项自动带上：-nn/-B 4096/-s 0 全包，支持 -p 端口/-host 主机/-f BPF 过滤）；tidwatch 新命令：单线程 State/wchan/内核栈/CPU 秒级采样+自动判读（D 状态活动/冻结分类、冻结≥5s 按 wchan 归因）；flamegraph 新增 -t 线程级采样；两嵌入命令非 root 一律拒绝；lazy-func 载荷模式使启动开销仅 ~50ms（vs 注释平铺 350ms） |
| v2.5.28 | 2026-11-27 | 全量缺陷修复版（22 笔，多环境红绿+四轮独立复核+对抗审计）：analyze_log_v2 内嵌分析器升 v21 并修慢 SQL 提取三缺陷（无 unique id 记录整条丢失、SQL 字面量含 bind x:/execute x: 被碎段、同语句不同绑定值指纹裂桶），2GB 内存护栏改当前 RSS 判定、逐行关联缓存加容量上限、vsql 查询加超时；recover_table 坏元组只丢该行不回滚整页、标识符 quote_ident（混合大小写/含引号 schema 可用）、产物名微秒精度防同秒混批；vtop OS 采样空基线整块显示 '-'（不再打自开机累计假速率）；awr 混代快照 WAL/pagewriter 不再以累积值冒充窗口增量、pw 日志合成回填 LSN、awr create 不再对停采项告警；relxlog/xlogcom 在 pg_xlogdump 失败时报错退出（原空表假成功）；wdr event 缺失时的 Top 清单限窗口内；collect_log PATH 调用/双用户路径/临时文件清理修正；workload 快照文件按端口+用户隔离；kill/tabstat/tabsize/wdr_tabstat/sqlhc 等参数引号转义与数值校验补齐；vtop HINT 默认框回到 HINT 标签（开屏 Enter=命令行，方向键才进入子屏条目） |（同日追加未随发版先记档：tidwatch 单线程秒级采样+自动判读、flamegraph -t 线程级采样——见下一版）
| v2.5.27 | 2026-11-24 | awr：Database Parameters 段新增 Role / Database-level GUC 子表（ALTER ROLE/DATABASE ... SET 的按用户/按库覆盖，取窗口 END 快照值；awrdiff 同步给出增/改/删增量表）；Filesystem Usage 段新增目录大小表（data_dir、WAL 目录、各自定义表空间 du 实测，pg_location 型表空间标注 inside data_dir 防重复求和）；主 df 表转置——Begin/End 进第一列、每文件系统两行，Delta 两列跨行完全居中；删除伪文件系统过滤（tmpfs 如 /dev/shm 占用可见） |
| v2.5.26 | 2026-11-23 | as：实例 pid 不再必填——不带参数默认当前 `$PGPORT` 实例，pid 自动解析（TCP 监听优先，`$PGDATA/postmaster.pid` 兜底）；`as <pid>` 显式形态保留；实例横幅标注 port/pid；端口无监听、pid 属其他 OS 用户等场景给出明确指引 |
| v2.5.25 | 2026-11-19 | B 模式（MySQL 兼容）加固：SQL 文本拼接 `||` 全量改 CONCAT()（B 模式库中 `||` 为逻辑 OR，拼接输出错乱），数组拼接改 array_cat，NULL 语义敏感处保持旧行为；CONCAT() 对 inet 参数丢网络掩码处显式 ::text；多环境实测稳态输出逐字节一致、全命令零报错 |
| v2.5.24 | 2026-11-16 | vtop：主屏 OS/DB 双频刷新（-i/-O 独立控制，段横幅带采样时刻）；iostat 子屏新增线程级 IO top、多路径/表空间/WAL 设备链；新增 OS 内存子屏 f=osmem（meminfo 组件、缺页与回收、zone 水位仪、buddyinfo 阶分布）；DB 子屏默认 5s |；11-18 同号修订：CPU 子屏核行按负载倒序（并列取 CPU 号小）+top30 截断、HINT 光标【】→[] 零位移黄粗+启动默认落 s=sess、PROCS 染红（d_threads>0 或 r+b>lcpu）、FS 染红（size/inode 使用率>90%）
| v2.5.23 | 2026-11-15 | vtop：主屏新增 vbcpu%（端口绑定实例进程树 CPU）、OS 子屏四页 d/c/v/n（iostat/cpu/vmstat/net，cpu 超 20 核 Top30+忙闲十档，net 含 nstat 计数器箱）；se 知识库清理不适用于集中式部署的内容；新增 sqlpatch 命令（SQL PATCH 全周期，hint 原样贴自动补引号/剥皮/@文件） |
| v2.5.22 | 2026-11-05 | awr：OS Memory 表补 KernelStack/AnonPages/Unevictable/AnonHugePages/Committed_AS/VmallocUsed 六键；进程段新增 Page Tables(VmPTE)/Swapped(VmSwap) 行（旧快照自动隐藏）——内存构成逐项判读；同日修订：flamegraph 采样统一 DWARF 调用链（--call-graph dwarf），产物改为 tar.gz 三件套（SVG 火焰图 + perf report 占比报告 + perf script 调用栈明细），打包后清理中间文件；次日修订：vtop 主屏修复——多段查询共用单管线超时预算时整屏误报 db unreachable（子屏正常）的缺陷，改为逐段独立采集 + 帧级时限 + 双通道并行（任意时刻至多 2 个连接），慢段只影响自身区域、整屏不再判死；再次修订：mem 会话内存三段在备库（只读实例）因临时表建表失败而整段报错，改为单次采样内联回灌——不建任何库对象，主备同一条只读路径，三段共享同一份冻结快照，大上下文规模实例（数万行）实测 6 秒完成 |
| v2.5.21 | 2026-11-04 | awr：Load Profile 每秒列格式统一（千级以上 K/M/B 换算，不足千保两位小数，各数据行同一规则）；awr topsql 屏显总耗时列单位改为毫秒并与表头标注对齐（与报告内 SQL 统计表同单位）；采样器抓栈失败/空返回留痕 |
| v2.5.20 | 2026-11-01 | awr：数据根目录（datadir）功能多轮独立复核修复（整体搬移失败路径、迁移并发安全等数十项）；enable -i 采样间隔最小 10 分钟；cron 门控条目去路径化（更换数据根目录后间隔设置不再静默失效）；数据级清理全面消除 rm（改 mv），迁移 / 采集 / baseline / purge 补共享端口锁 |
| v2.5.19 | 2026-10-31 | awr：Softirq/IRQ per CPU 分布矩阵（cpu 行×类别/IRQ 列，含 %irq/%sirq 每核时间列、Total、Top 列，默认折叠，全零项不占列）与 Softirq/IRQ 类型对应表（含 Delta；IRQ 表附内核设备原文与 NUMA Node 列）；NUMA 章节并入单表（拓扑+numastat 窗口增量+DB Pages/DB Share），新增 Auto NUMA Balancing 五指标窗口增量、DB Memory Placement（postmaster numa_maps 每节点已落页 + Top 10 映射明细）；快照 /proc 采集增加 timeout 防御；analyze_log_v2 内嵌脚本合入 v20.1；awr enable 支持 -d 保留天数 / -i 采样间隔 / -D 数据根目录（可选，默认 8 天 / 60 分钟 / 家目录），awr config datadir 更换数据根（已有数据整体搬移，失败即报错） |
| v2.5.18 | 2026-10-30 | awr：TCP Sockets / Conntrack 章节并入 DB Process 的 Per-minute detail 折叠表（默认收起）——LISTEN Recv-Q、TCP Total、四个常见 TCP 状态、FIN-WAIT-1/2（FW1/FW2 双数）、Conntrack Used/Limit、postmaster 数据目录 reg fd 三桶 DBFile/TempFile/XLog（live(deleted) 格式），罕见 TCP 状态出现非零才动态加列；采样器新增每分钟 dbfd 行；RX Missed 并入网卡表当列；Bond 空节标注；sqltext explain search_path 补 public 兜底 |
| v2.5.17 | 2026-10-26 | awr 对象统计对全局共享目录表去重（统一归 postgres 一行）；awr topsql 新增 plan / memory / spill 三个排序维度 |
| v2.5.16 | 2026-10-21 | pagewriter 刷脏监控：5 分钟采样、`awr pagew` 命令、报告 Pagewriter Status 节；MSSQL 兼容模式下 size 列别名报错修复 |
| v2.5.15 | 2026-10-20 | awrrpt 自动生成配对日志分析报告（`awronly` 可跳过），双产物打包；awr create 输出采集明细；兼容 G100 2.2.10 视图差异 |
| v2.5.13 | 2026-10-15 | 对象级 I/O 榜与 Top SQL 内存 / 落盘榜；Load Profile 新增 SQL calls；SQL id 可点击；内存上下文按家族归并 |
| v2.5.12 | 2026-10-11 | 产品化审查批：输出英文化、vtop 备库读数修复、日志读取改流式（大日志不再占用大量内存） |
| v2.5.11 | 2026-10-10 | 审计修复 12 项：wdr 计数器回退防护、awr 引导文案、vtop 子屏状态与临时文件清理、asp 状态过滤等 |
| v2.5.10 | 2026-10-10 | sqlstat plan_hash 算法统一；vtop topsql 与 as 对齐；vtop REPL 优先显示同步备库；sqlhc 日志搜索限定 pg_log；awr sqlhist 修复 |
| v2.5.9 | 2026-09-29 | awr list 主机名列移到末列；vtop 新增 g（线程栈）子屏 |
| v2.5.8 | 2026-09-28 | vtop 新增 11 个子屏与跨帧增量；主屏 OS 区改版；审计修复 14 处；sqlhc 反查真实 schema |
| v2.5.7 | 2026-09-20 | DB 进程 fd 分类：PGDATA 与 PGHOME 双树 + 表空间注册表；新增 TAB 命令补全安装 |
| v2.5.6 | 2026-09-20 | fd 分类改为类型与目录两层，溢出目录行恒显示；sqlhc 日志搜索增强 |
| v2.5.4 | 2026-09-17 | DB Process 节新增 Open FDs 分类与监听端口 TCP 状态；OS 统计指标项大小写统一 |
| v2.5.3 | 2026-09-17 | awr sqlhist 修复（按 sql_id 过滤、列错位）与输出格式统一 |
| v2.5.2 | 2026-09-17 | 新增 awr sqlhist；collect_log 集成 AWR 报告；sqlhc 嵌套视图展开 |
| v2.5.1 | 2026-09-17 | sqlhc 视图递归展开到基表；dmesg 上下文行与 gawk 能力守护 |
| v2.5.0 | 2026-09-17 | 新增 DB Process、OS Kernel Parameters、Kernel Messages 三节；物理读改用 fileIOStat 直计数器 |
| v2.4.9 | 2026-09-16 | 移除 Top 10 文件 I/O 四表，Load Profile 新增物理 I/O 四行；ASH 子表无条件渲染 |
| v2.4.8 | 2026-09-16 | 后台线程 CPU% 改按单线程采集；新增 Filesystem Usage 小节 |
| v2.4.7 | 2026-09-14 | Max Session Memory Sample 增加 client_info 列 |
| v2.4.6 | 2026-09-14 | 表级 I/O 榜列头改为 dbname / schema / object 三列；内存采样列精简 |
| v2.4.5 | 2026-09-14 | 新增表级 Top-10 文件 I/O 与 Max Session Memory Sample；Load Profile 增 WAL 与 pagewriter 行 |
| v2.4.4 | 2026-09-13 | 新增 awr ltx 屏幕报告；修复屏幕报告取不到采样日志目录 |
| v2.4.3 | 2026-09-13 | 全命令分发器硬化：数据错误不再打印满屏帮助 |
| v2.4.2 | 2026-09-13 | awr 输入校验硬化：begin >= end 明确报错，区分数据错与参数错 |
| v2.4.1 | 2026-09-13 | awr 屏幕报告按快照分组渲染，多快照窗口速度明显提升 |
| v2.4.0 | 2026-09-11 | awr baseline 基线命令族；快照核心数据守卫；若干行为修正 |
| v2.3.1 | 2026-09-09 | se 知识库改为 gzip + base64 内嵌，脚本体积缩小约 290KB |
| v2.3.0 | 2026-09-09 | 新增 se 等待事件知识库：417 个事件，含全称、含义、源码级触发点与解决方案 |
| v2.2.0 | 2026-09-09 | awr 屏幕报告新增 cpu / io / page / replstat / replslot / replay 六命令；statement 采集瘦身 |
| v2.1.0 | 2026-09-08 | awr 屏幕报告四命令（topsql / event / summary / tabstat）；新增 file_iostat 采集；ASH 数据源改用函数 |
| v2.0.11 | 2026-09-03 | 报告头新增 OS Version；awrdiff 等窗守卫；数据库未启动时不产生快照 |
| v2.0.10 | 2026-09-02 | 支持备库快照：ASH 走 local_active_session，新增 walreceiver 采样 |
| v2.0.9 | 2026-08-31 | awrrpt 新增 Active Session History 节；TCP RTT 可观测 |
| v2.0.8 | 2026-08-29 | 网络阻塞与丢包可观测性；报告阈值着色；报告头显示数据库角色 |
| v2.0.7 | 2026-08-28 | OS 每分钟明细与报告折叠 |
| v2.0.6 | 2026-08-26 | 全量审计修复：tps / slow / mem / vtop / sqlhc / ssh_setup / 锁分析等 |
| v2.0.5 | 2026-08-24 | tabsize 输出顺序固定 |
| v2.0.4 | 2026-08-24 | vtop 会话内存排行按内存降序 |
| v2.0.3 | 2026-08-24 | 报告头拆分采集版本与生成版本 |
| v2.0.2 | 2026-08-24 | awr show 显示数据目录 |
| v2.0.1 | 2026-08-22 | wdr_event 支持 -E 单事件历史统计 |
| v2.0.0 | 2026-08-21 | 生产加固：vtop 刷新与状态防护、awr 超时与文件权限、孤儿快照清理 |
| v1.4.20 | 2026-08-21 | 新增 vtop 实时监控；快照 CSV 改 gzip 存储 |
| v1.4.19 | 2026-08-20 | awr OS 统计增强；报告换 Oracle AWR 配色；lsds 支持 --raw |
| v1.4.18 | 2026-08-20 | awr 存储按端口隔离；全局选项 -P；lockchain 2PC 判据修正 |
| v1.4.17 | 2026-08-19 | 修正 awr create -d 的报错文案 |
| v1.4.16 | 2026-08-19 | awr 快照清单排序与按日期过滤、自动清理、采样间隔可配 |
| v1.4.15 | 2026-08-18 | 修复 GAUSSLOG 环境变量检测 |
| v1.4.14 | 2026-08-18 | sqlhc / sqltext 支持压缩与轮转日志 |
| v1.4.13 | 2026-08-18 | awr 快照体系重构；新增 osw_netstat |
| v1.4.12 | 2026-08-17 | awr 集成 baseline；恢复单文件发布 |
| v1.4.11 | 2026-05-25 | 模块化结构（commands/ + lib/） |

## License

MIT License
