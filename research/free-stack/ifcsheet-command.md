# IfcSheet 原生命令入口（不编写出图引擎）
原始文档及CI见 ROUND03_生产衔接.md。Windows PowerShell示例；确认开源代码、依赖和运行环境可信，使用独立目录。没有收费API。仅调用原项目，以下命令尚未在本机执行。
```powershell
git clone https://github.com/BIMvoice/ifc-sheet.git
Set-Location ifc-sheet
git checkout 8f44fd45dc5278212d8dca863e302c04925a579b
node --version
corepack pnpm --version
corepack pnpm install --frozen-lockfile
$env:IFCSHEET_PREBUILT_WASM_URL = 'https://raw.githubusercontent.com/BIMvoice/ifc-sheet/048e92d6ca089e5142d50d21863174db76f80a1f'
corepack pnpm build:wasm:fetch
corepack pnpm exec turbo run build --filter=@bimvoice/ifcsheet
node packages/ifcsheet/dist/bin.js --version
```
每个命令检查退出码；若不成功先停依赖节点，不跳过上游校验。corepack/pnpm下载可能要求网络及本地审批；不自动绕过。若固定预编译包被官方校验拒绝，不强制换包；检查manifest与固定源码或由上游官方构建解决。
实际官方样本（路径相对于上游仓库）：
```powershell
$cli = (Resolve-Path 'packages/ifcsheet/dist/bin.js').Path
$ifc = (Resolve-Path 'apps/viewer/src/test/__fixtures__/AC20-FZK-Haus.ifc').Path
$out = Join-Path (Get-Location) 'local-check-output'
if (Test-Path $out) { throw 'Use a new output directory.' }
New-Item -ItemType Directory -Path $out | Out-Null
$before = (Get-FileHash $ifc -Algorithm SHA256).Hash
node $cli check $ifc --json | Tee-Object (Join-Path $out 'readiness.json')
# check=1 may mean missing information; inspect findings before proceeding.
node $cli build $ifc --annotate --out (Join-Path $out 'set.pdf') --dxf (Join-Path $out 'dxf') --handover (Join-Path $out 'pack.zip')
if ($LASTEXITCODE -ne 0) { throw 'Build failed; inspect upstream logs.' }
node $cli check-drawings $ifc --annotate --json --fail-on error | Tee-Object (Join-Path $out 'drawing-check.json')
$drawingCheckExit = $LASTEXITCODE
if ((Get-FileHash $ifc -Algorithm SHA256).Hash -ne $before) { throw 'Original changed.' }
Write-Output "Drawing check exit: $drawingCheckExit"
```
build 与 check-drawings 均采用 --annotate，以相同输入及配置核对同一生成策略。若需未标注基线，在另一输出目录运行，不覆盖标注成果。若 readiness 返回2或无法解析报告，先纠正命令/文件；不能直接推进。可选上游测试：corepack pnpm exec turbo run build --filter="@bimvoice/ifcsheet..." 后 node --test scripts/pack-ifcsheet.install.test.mjs；非必要不跑全仓库。模型存在缺项、图纸报告有错误及本地字体等需核查，不能自动签发。
MCP仅在CLI跑通后选配，按原 docs/guide/ifcsheet-mcp.md 构建 @ifc-lite/mcp，node packages/mcp/dist/cli.js --allow 绝对项目目录；保持stdio、限制访问范围。首次无需云AI或MCP。