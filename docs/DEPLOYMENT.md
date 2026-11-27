# إعداد بيئة التشغيل

## الحاويات التعليمية (اختيارية)
تحتاج Podman rootless وصلاحيات مستخدم عادي. يظل الوصول عبر loopback فقط. لا تستخدم هذه الخدمات كخدمات إنتاجية ولا تعرضها للإنترنت. شغّل كل حاوية فقط إذا كانت الموارد والمنافذ متاحة. هذه أوامر لإعادة بناء البيئة وليست صوراً مخزنة في Git.

```sh
podman network create --internal star-lab-internal
podman network create --internal star-webgoat-internal
podman pull docker.io/bkimminich/juice-shop@sha256:adaf6a6ca50f772dff7d2fe56972c659e81a61e0dbbe607c2b39fefd436e6153
podman pull docker.io/webgoat/webgoat@sha256:95c23e70502d0e0e11a826a73889e2ca93f965171202c17c0c59353ba67be86a
podman run -d --name star-juice-shop --network star-lab-internal -p 127.0.0.1:3000:3000 --memory=768m --cpus=1 --pids-limit=128 --cap-drop=all --security-opt=no-new-privileges docker.io/bkimminich/juice-shop@sha256:adaf6a6ca50f772dff7d2fe56972c659e81a61e0dbbe607c2b39fefd436e6153
podman run -d --name star-webgoat --network star-webgoat-internal -p 127.0.0.1:8080:8080 -p 127.0.0.1:9090:9090 --memory=1024m --cpus=1 --pids-limit=160 --cap-drop=all --security-opt=no-new-privileges -e JAVA_TOOL_OPTIONS='-Xms128m -Xmx512m' docker.io/webgoat/webgoat@sha256:95c23e70502d0e0e11a826a73889e2ca93f965171202c17c0c59353ba67be86a
```

افحص الشبكتين باستخدام podman network inspect وتحقق من عدم وجود default route في الحاويات. لا تعتبر غياب المسار وحده شهادة عزل كاملة.

## systemd (اختياري)
القوالب في deploy/systemd تفترض أن النسخة موجودة في ~/juice. تُحفظ تحت أسماء juice-* حتى لا تستبدل وحدات STAR الحالية. بعد إعداد قاعدة البيانات بواسطة soc/seed_training.py، راجع القوالب وانسخها إلى ~/.config/systemd/user/ ثم systemctl --user daemon-reload. فعّلها فقط عندما تكون منافذ 8890 و8891 و8892 غير مستخدمة.
```sh
systemctl --user enable --now juice-lab.service juice-soc.service juice-monitor.service juice-probe.timer
```
المؤقت كل خمس دقائق، والتغطية لا تعتمد إلا بعد 24 ساعة من القياسات دون فجوة تتجاوز ست دقائق.

## أدوات التحليل
Ghidra، Cutter/Rizin، GDB، binutils، file، strace، YARA، TShark، MinGW (اختياري). تُثبّت من مصادرها الرسمية وفق نظامك. ثبّت Volatility 3 في بيئة مستقلة:
```sh
python3 -m venv .volatility-env
.volatility-env/bin/pip install volatility3==2.28.2
.volatility-env/bin/vol --help
```
MCP الاختياري: ثبّت mcp في بيئة مستقلة وشغّل monitor/monitor_mcp.py عبر stdio؛ الأداة الوحيدة local_health.

## Alpine VM
قالب vm/alpine-template.xml يصف إعداد KVM: ذاكرة 768 MiB، CPU واحد، قرص QCOW2 افتراضي 16 GiB، دون بطاقة شبكة أو مجلدات مشاركة. المسارات placeholders يجب استبدالها محلياً بقرص جديد مخصص وISO رسمي متحقق من SHA-256؛ لا تستخدم قرص المضيف. ثبّت Alpine من وسيط محلي بحزم syslinux اللازمة، ثم افصل ISO بعد إيقاف الضيف واضبط الإقلاع من القرص. حزم التحليل المستخدمة: file, binutils, jq, sqlite, strace. لا تُرفع صور الأقراص أو snapshots المحتوية على جلسات وكلمات مرور إلى GitHub.

## الاستعادة
أوقف الضيف بشكل سليم قبل نسخ QCOW2. افحص النسخة qemu-img check واحفظ SHA256SUMS وملفات تعريف VM. احفظ نسخة خارجية مشفرة؛ لا تستعد فوق الأصل دون نقطة حفظ ومراجعة المسارات.
