#!/usr/bin/env python3
"""python3 run_lab.py --self-test | --session show|diff|resume | --demo [--png tower.png]

Сессии: каждый прогон --self-test дописывает строку в sessions/sessions.jsonl
(append-only, как HISTORY.md) и обновляет sessions/LATEST.json.
  --no-session   прогон без записи сессии
  --note "..."   заметка к сессии (видна в --session show)
"""
import sys

from triad_lab import gates


def main(argv):
    if "--self-test" in argv or len(argv) == 0:
        res = gates.run_all(verbose=True)
        if "--no-session" not in argv:
            from triad_lab import sessions
            note = ""
            if "--note" in argv:
                i = argv.index("--note")
                note = argv[i + 1] if i + 1 < len(argv) else ""
            rec = sessions.record(res, note=note, argv=argv)
            jsonl, latest = sessions.save(rec)
            print("-" * 86)
            print(f"  сессия {rec['id']} записана: {jsonl}")
            print(f"  digest {rec['digest'][:12]} · сводка PASS {rec['summary']['pass']} · "
                  f"FAIL {rec['summary']['fail']} · SKIP {rec['summary']['skip']} · INFO {rec['summary']['info']}")
            print(f"  продолжение: python3 run_lab.py --session resume | diff | show")
        return 0 if not any(g.status == "FAIL" for g in res) else 1
    if "--session" in argv:
        from triad_lab import sessions
        i = argv.index("--session")
        cmd = argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith("--") else "show"
        recs = sessions.load()
        if not recs:
            print("журнал сессий пуст: сначала выполните python3 run_lab.py --self-test")
            return 2
        if cmd == "show":
            last = 10
            if "--last" in argv:
                j = argv.index("--last")
                last = int(argv[j + 1]) if j + 1 < len(argv) else 10
            sessions.print_show(recs, last=last)
        elif cmd == "diff":
            if len(recs) < 2:
                print(f"в журнале {len(recs)} сессия(й): diff требует две; выполните self-test ещё раз")
                return 2
            sessions.print_diff(sessions.diff(recs[-2], recs[-1]))
        elif cmd == "resume":
            sessions.print_resume(recs[-1])
        else:
            print(f"неизвестная команда --session {cmd}: используйте show | diff | resume")
            return 2
        return 0
    if "--demo" in argv:
        from triad_lab import viz
        png = argv[argv.index("--png") + 1] if "--png" in argv else "tower.png"
        viz.demo(png)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
