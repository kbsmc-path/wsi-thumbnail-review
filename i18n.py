"""
Korean / English strings for both tools.

One program, two languages — rather than two copies of each program that drift apart.
The GUI rebuilds itself when the language changes (all state lives on the App object,
not in the widgets), so no per-widget bookkeeping is needed.

    import i18n
    from i18n import t
    i18n.set_lang("en")
    t("move_sel")                      -> "Move selected (Enter)"
    t("sel_count", n=3, total=628)     -> "3 selected of 628"
"""

LANGS = [("한국어", "ko"), ("English", "en")]
DEFAULT = "ko"
_lang = DEFAULT


def set_lang(code):
    global _lang
    _lang = code if code in STRINGS else DEFAULT


def get_lang():
    return _lang


def lang_label(code=None):
    code = code or _lang
    for label, c in LANGS:
        if c == code:
            return label
    return LANGS[0][0]


def code_for(label):
    for lb, c in LANGS:
        if lb == label:
            return c
    return DEFAULT


def t(key, **kw):
    s = STRINGS.get(_lang, {}).get(key)
    if s is None:
        s = STRINGS[DEFAULT].get(key, key)
    return s.format(**kw) if kw else s


STRINGS = {
# =============================================================== 한국어
"ko": {
    # ---- shared ----
    "language": "언어",
    "browse": "찾아보기...",
    "cancel": "취소",
    "close_confirm_title": "종료 확인",
    "none": "없음",
    "yes_have": "있음",

    # ---- wsi_review: toolbar ----
    "app_title": "WSI 썸네일 리뷰",
    "src_folder": "원본 폴더",
    "dst_folder": "이동 폴더",
    "rescan": "다시 스캔 (F5)",
    "move_sel": "선택 파일 이동 (Enter)",
    "undo_btn": "되돌리기 (Ctrl+Z)",
    "group_btn": "그룹 지정 (G)",
    "sort": "정렬",
    "size": "크기",
    "find_name": "파일명 찾기",
    "clear": "지우기",
    "adjust_title": "③ 화면 보정",
    "adjust_note": "흐린 슬라이드가 잘 보이게 먼저 맞추세요 · 화면에만 적용, 파일은 그대로",
    "saturation": "채도",
    "gamma": "감마",
    "gamma_hint": "(낮추면 진해짐)",
    "reset": "원래대로",
    "faint_preset": "연한 슬라이드용",
    "zoom_reset": "줌 초기화 (0)",
    "unpin": "고정 해제",
    "pick_slide": "(슬라이드를 선택하세요)",
    "pin_none": "고정 슬라이드: 없음 (P 키로 고정)",
    "pin_on": "고정: {name}{hidden}   (위쪽과 같은 배율)",
    "pin_hidden": "  [필터에 가려짐]",
    "zoom_pct": "   [줌 {pct:.0f}%]",

    # ---- sorts ----
    "sort_name": "이름",
    "sort_name_desc": "이름 역순",
    "sort_mtime_asc": "수정일 (오래된 순)",
    "sort_mtime_desc": "수정일 (최신 순)",
    "sort_size_asc": "크기 (작은 순)",
    "sort_size_desc": "크기 (큰 순)",

    # ---- wsi_review: status ----
    "pick_src": "원본 폴더를 선택하세요. [찾아보기...] 버튼을 누르거나 경로를 직접 입력하고 F5.",
    "folder_missing": "폴더를 찾을 수 없습니다: {path}",
    "folder_missing_title": "폴더 없음",
    "folder_missing_msg": "원본 폴더를 찾을 수 없습니다:\n{path}",
    "scanning": "{n}개 파일 발견. 썸네일 읽는 중...",
    "plan": "캐시된 썸네일 {cached}개, 새로 읽을 것 {missing}개 ...",
    "loading": "썸네일 읽는 중... {done}/{total}",
    "ready": "{n}개 준비 완료 ({sec:.1f}초, 캐시 {cached}개 / 새로 읽음 {fresh}개",
    "ready_err": ", 오류 {errs}개)",
    "ready_hint": "   Ctrl+클릭/Space=선택  Enter=이동  P=고정  Ctrl+Z=취소",
    "shown": "{shown} / {total}개 표시",
    "hidden_n": " ({n}개 숨김)",
    "sel_count": "{n}개 선택 / 전체 {total}개",
    "sel_hidden": "  (그 중 {n}개는 현재 필터에 가려져 있지만 이동 대상에 포함됩니다)",
    "sel_hint": "   Enter = 선택 파일 이동",
    "size_status": "썸네일 크기: {px}px, 한 줄에 {cols}개",
    "busy": "이전 작업이 끝날 때까지 기다려 주세요.",
    "no_pin": "고정된 슬라이드가 없습니다.",
    "unpinned": "고정 해제: {name}",

    # ---- wsi_review: move ----
    "nothing_selected": "선택된 파일이 없습니다 (Ctrl+클릭 또는 Space로 선택).",
    "set_dst_first": "이동 폴더를 먼저 지정하세요.",
    "same_folder": "이동 폴더가 원본 폴더와 같습니다.",
    "error": "오류",
    "diff_drive_title": "다른 드라이브",
    "diff_drive_msg": "원본과 이동 폴더가 서로 다른 드라이브입니다. 파일이 복사된 뒤 삭제되므로 "
                      "수 GB 슬라이드는 매우 느립니다.\n\n계속할까요?",
    "moving": "{n}개 이동 중 → {dst}",
    "move_failed": "이동 실패",
    "moved": "{n}개 이동 완료. {left}개 남음.  (Ctrl+Z로 되돌리기)",
    "close_busy_move": "파일 이동이 진행 중입니다. 정말 종료하시겠습니까?",
    "nothing_undo": "되돌릴 작업이 없습니다.",
    "undoing": "{what} 되돌리는 중... {n}개",
    "undo_move": "이동",
    "undo_rename": "이름 변경",
    "undo_failed": "되돌리기 실패",
    "undo_done": "되돌리기 완료: {n}개",
    "undo_exists": "원래 위치에 같은 이름의 파일이 이미 있어 덮어쓰지 않았습니다: {path}",
    "undo_left": "{n}개는 되돌리지 못했습니다. 원인을 해결한 뒤 Ctrl+Z로 다시 시도할 수 있습니다.",
    "log_locked": "기록 파일을 열 수 없어 작업을 하지 않았습니다 (파일은 그대로입니다):\n{path}\n({err})\n\n"
                  "이 파일이 다른 프로그램(Excel 등)에서 열려 있으면 닫고 다시 시도하세요.",
    "worker_error": "예기치 않은 오류로 작업이 중간에 멈췄습니다: {err}\n"
                    "(처리된 파일까지만 반영되었습니다. 자세한 내용은 wsi_review.log)",

    # ---- wsi_review: group rename ----
    "group_pick_first": "그룹으로 묶을 파일을 먼저 선택하세요 (Ctrl+클릭 또는 Space).",
    "name_format_title": "이름 형식",
    "name_format_msg": "쉼표로 구분된 블록 항목이 없어 그룹을 지정할 수 없습니다:\n\n{names}",
    "renaming": "이름 변경 중... {n}개",
    "rename_failed": "이름 변경 실패",
    "rename_exists": "{name}: 같은 이름의 파일이 이미 있습니다",
    "rename_done": "{n}개 이름 변경 완료 (선택 해제됨). 이름순으로 정렬하면 같은 그룹끼리 "
                   "붙어서 보입니다.  (Ctrl+Z로 되돌리기)",
    "dlg_group_title": "그룹 지정 - 정렬이 맞는 슬라이드 묶기",
    "dlg_group_info": "정렬이 맞는 H&E와 면역염색 슬라이드를 하나의 블록 그룹으로 묶습니다.\n"
                      "블록 항목 뒤에 표시가 붙어서, 이름순으로 정렬하면 그 쌍이 붙어서 보입니다.",
    "dlg_suffix": "블록 뒤에 붙일 표시:",
    "dlg_suffix_hint": "(비우면 그룹 표시를 제거합니다)",
    "dlg_apply": "이름 변경",
    "dlg_no_change": "(변경 없음)",
    "dlg_exists": "[같은 이름이 이미 있음]",
    "dlg_no_block": "블록 항목이 없어 변경 불가",
    "dlg_dup": "[선택한 다른 파일과 새 이름이 겹침]",
    "dlg_bad_suffix": "표시에 쓸 수 없는 문자가 있습니다: 쉼표(,), 점 두 개(..), < > : \" / \\ | ? *",
    "dlg_clearing": "\n표시를 비웠으므로 기존 그룹 표시가 제거됩니다.\n",

    # ---- wsi_review: toolbar layout, folder check, help (v1.1 GUI) ----
    "step_src": "① 원본 폴더",
    "step_dst": "② 이동 폴더",
    "hint_src_empty": "먼저 원본 폴더를 지정하세요 — [찾아보기...] 또는 경로 입력 후 Enter",
    "hint_src_missing": "폴더를 찾을 수 없습니다 — 경로를 확인하세요",
    "hint_src_rescan": "Enter 또는 F5를 누르면 이 폴더를 스캔합니다",
    "hint_dst_empty": "이동 폴더를 지정하세요 — 골라낸 슬라이드가 여기로 옮겨집니다",
    "hint_dst_same": "원본 폴더와 같습니다 — 다른 폴더를 지정하세요",
    "hint_dst_file": "폴더가 아니라 파일입니다 — 다른 경로를 지정하세요",
    "hint_dst_new": "아직 없는 폴더 — 처음 이동할 때 만들어집니다",
    "hint_dst_drive": "원본과 다른 드라이브 — 이동이 '복사 후 삭제'라서 느립니다",
    "dst_not_folder": "이동 폴더 경로가 폴더가 아니라 파일입니다.",
    "dst_set": "이동 폴더: {path}",
    "grp_files": "파일 작업",
    "grp_view": "보기",
    "grp_find": "파일명 찾기 (Ctrl+F)",
    "pill_none": "선택 없음",
    "pill_sel": "{n}개 선택",
    "pill_sel_hidden": "{n}개 선택 (숨김 {h})",
    "adjust_btn": "③ 화면 보정",
    "help_btn": "단축키 (F1)",
    "tip_browse_src": "검토할 슬라이드(.svs)가 있는 폴더를 고릅니다. 고르면 바로 스캔합니다.",
    "tip_browse_dst": "골라낸 슬라이드를 옮길 폴더입니다. 없는 폴더도 됩니다(처음 이동할 때 생성).",
    "tip_rescan": "원본 폴더를 다시 읽습니다 (F5)",
    "tip_sel": "선택된 슬라이드 수 (빨간 테두리)\nCtrl+클릭·Space = 선택,  Shift+클릭 = 범위,  "
               "Ctrl+A = 모두,  Esc = 해제",
    "tip_move": "선택한 슬라이드를 이동 폴더로 옮깁니다 (Enter 또는 M)\n→ {dst}\n"
                "Ctrl+Z로 되돌릴 수 있고, move_log.csv에 기록됩니다.",
    "tip_move_nodst": "(이동 폴더 미지정)",
    "tip_group": "선택한 H&E·면역염색 슬라이드를 한 그룹으로 묶습니다 (블록 이름 A → A_1)",
    "tip_undo": "마지막 이동 또는 이름 변경을 되돌립니다",
    "tip_size": "썸네일 크기 — 끌어서 조절 · 그리드에서 Ctrl+휠 · + / − 키",
    "tip_adjust": "채도·감마 보정 줄을 열고 닫습니다. 화면에만 적용되고 파일은 바뀌지 않습니다.\n"
                  "● 표시 = 보정이 적용 중",
    "tip_find": "파일명 일부를 입력하면 바로 걸러집니다.\nEnter 또는 Esc = 목록으로 돌아가기",
    "tip_help": "전체 단축키 목록 (F1)",
    "empty_pick_src": "① 원본 폴더를 먼저 지정하세요\n\n위쪽 [찾아보기...]를 누르거나 경로를 입력하고 Enter",
    "empty_src_missing": "원본 폴더를 찾을 수 없습니다\n{path}\n\n경로를 확인하거나 [찾아보기...]로 다시 고르세요",
    "empty_no_files": "이 폴더에는 슬라이드 파일(.svs / .tif)이 없습니다\n{path}",
    "empty_filtered": "'{q}' 와(과) 일치하는 파일이 없습니다\n\n[지우기]를 누르면 모두 표시됩니다",
    "help_title": "단축키",
    "help_close": "닫기",
    "help_body": "#선택\n"
                 "클릭|크게 보기 (선택 아님)\n"
                 "Ctrl+클릭 · Space|선택 / 해제 (빨간 테두리)\n"
                 "Shift+클릭|범위 선택\n"
                 "Ctrl+A · Esc|모두 선택 · 선택 해제\n"
                 "← → ↑ ↓ · Home/End · PgUp/PgDn|슬라이드 사이 이동\n"
                 "#파일 작업\n"
                 "Enter · M|선택한 파일을 이동 폴더로 이동\n"
                 "Ctrl+Z|마지막 이동 / 이름 변경 되돌리기\n"
                 "G|선택한 파일 그룹 지정 (블록 A → A_1)\n"
                 "R · Shift+R|정합(registration) 필요 표시 / 해제 · 메모와 함께 표시\n"
                 "Ctrl+R|정합 표시된 쌍만 보기\n"
                 "Ctrl+E|작업 내용 내보내기 (XLSX + CSV)\n"
                 "#비교 · 미리보기\n"
                 "P|비교용 고정 (같은 슬라이드에서 다시 P = 해제)\n"
                 "Shift+P|고정 해제\n"
                 "휠 · 드래그 · 더블클릭|미리보기 줌 · 이동 · 줌 초기화\n"
                 "0|미리보기 줌 초기화\n"
                 "#보기 · 폴더\n"
                 "+ / − · Ctrl+휠|썸네일 크기\n"
                 "Ctrl+F|파일명 찾기\n"
                 "F5|원본 폴더 다시 스캔\n"
                 "F1 · ?|이 도움말",
    "help_note": "경로·파일명 입력칸에 커서가 있을 때는 한 글자 단축키(M, P, G, Enter 등)가 동작하지 "
                 "않습니다. Esc를 누르거나 썸네일을 클릭하면 다시 동작합니다.",
    # ---- wsi_review: registration flag / export ----
    "reg_btn": "정합 표시 (R)",
    "reg_note_btn": "정합 메모 (Shift+R)",
    "reg_only_mi": "정합 표시만 (Ctrl+R)",
    "reg_tag": "정합",
    "tip_reg": "선택한 슬라이드(없으면 포커스된 슬라이드)를 '정합(registration) 필요'로 표시합니다.\nH&E와 위치·방향이 맞지 않는 염색 슬라이드에 표시하세요. 다시 누르면 해제됩니다.",
    "tip_reg_note": "정합 표시와 함께 메모를 남깁니다 (rotate 180, flip 등)",
    "tip_reg_only": "정합 표시된 슬라이드와 같은 블록의 짝만 보여 줍니다",
    "tip_export": "남은 슬라이드 · 이동한 슬라이드 · 정합 표시 · 이름 변경 이력을\n엑셀(xlsx) 한 개와 CSV로 원본 폴더에 저장합니다",
    "export_btn": "내보내기 (Ctrl+E)",
    "reg_badge_pair": "정합 짝",
    "reg_nothing": "표시할 슬라이드가 없습니다 (클릭으로 포커스하거나 Ctrl+클릭으로 선택).",
    "reg_on": "정합 필요 표시: {name}{more}   (Shift+R = 메모, R = 해제)",
    "reg_off": "정합 표시 해제: {name}{more}",
    "reg_more": " 외 {n}개",
    "reg_noted": "메모 저장: {name}{more} → {note}",
    "reg_count": "   ·  정합 {n}개",
    "reg_only_on": "   [정합 표시만 보기]",
    "reg_save_failed": "{path} 저장 실패 (표시는 이번 실행 동안만 유지됩니다): {e}",
    "reg_dlg_title": "정합 메모",
    "reg_dlg_info": "{n}개 슬라이드를 '추후 정합(registration) 필요'로 표시합니다.\n"
                    "같은 accession + 블록(그룹 표시 포함)의 짝은 내보내기에 함께 기록됩니다.",
    "reg_dlg_note": "메모:",
    "reg_dlg_presets": "빠른 입력 (클릭 또는 Ctrl+1~5, 여러 개 가능):",
    "reg_dlg_save": "저장 (Enter)",
    "reg_dlg_remove": "표시 해제",
    "export_need_src": "먼저 원본 폴더를 지정하고 스캔하세요.",
    "export_done": "내보내기 완료: {path}",
    "export_done_title": "내보내기 완료",
    "export_done_msg": "다음 파일을 만들었습니다 ({dir}):\n\n{files}\n{notes}\n폴더를 열까요?",
    "export_notes": "\n참고:\n{notes}\n",
    "export_failed": "내보내기 실패",
    "export_failed_msg": "다음 폴더에 쓸 수 없습니다:\n{dir}\n\n{e}\n\n다른 폴더를 선택하세요.",
    "export_pick_dir": "내보낼 폴더 선택",
    "exp_note_no_dst": "이동 폴더가 지정되지 않아 excluded 시트는 비어 있습니다.",
    "exp_note_no_move_log": "이동 폴더에 move_log.csv가 없어 excluded 시트는 비어 있습니다: {path}",
    "exp_note_log_unreadable": "로그 파일을 읽을 수 없습니다: {path} ({e})",
    "exp_note_flags_unreadable": "review_flags.csv를 읽을 수 없습니다: {e}",
    "exp_note_not_loaded": "썸네일 {n}개는 아직 읽는 중이라 thumbnail 열이 'not loaded yet'입니다.",

    # ---- automatic suggestions ----
    "auto_btn": "자동 제안 (Ctrl+T)",
    "tip_auto": "썸네일의 조직 모양을 블록별로 비교해서\n옮길 후보(빈 파일 · 중복 H&E · 중복 염색)와 회전 정보를 제안합니다.\n파일은 자동으로 옮기지 않습니다.",
    "auto_only_mi": "자동 제안만",
    "tip_auto_only": "선택된 슬라이드가 있는 블록만(H&E와 염색 전부) 보기. 선택이 없으면 자동 제안이 있는 모든 블록",
    "auto_tag": "자동",
    "auto_fit": "일치 {score:.2f}",
    "auto_running": "자동 분석 중… {done}/{total}",
    "auto_done": "자동 분석 완료: 제안 {n}개 ({sec:.0f}초). [자동 제안] 창에서 종류별로 선택하세요.",
    "auto_failed": "자동 분석 실패: {e}",
    "auto_selected": "{what} {n}개를 선택했습니다. 확인 후 Enter로 이동하세요 (빼려면 Ctrl+클릭, 모두 해제는 Esc).",
    "auto_reg_done": "회전 정보를 정합 메모 {n}개로 입력했습니다.",
    "auto_dlg_title": "자동 제안",
    "auto_dlg_info": "썸네일의 조직 윤곽과 농담을 같은 accession + 블록 안에서 비교한 결과입니다. "
                     "제안일 뿐이므로 [선택]을 누른 뒤 화면에서 확인하고 직접 이동(Enter)하세요. "
                     "둥근 조직, 아주 작은 조직, 대조 조직이 함께 있는 슬라이드에서는 틀릴 수 있습니다.",
    "auto_run": "분석 시작",
    "auto_rerun": "다시 분석",
    "auto_none": "아직 분석하지 않았습니다 (7,000장에 약 6~10분, 그동안 계속 작업할 수 있습니다).",
    "auto_have": "제안 {n}개 (원본 폴더의 auto_suggest.csv에 저장됨)",
    "auto_dlg_close": "닫기",
    "auto_select": "선택",
    "auto_deselect": "해제",
    "auto_deselected": "{what} {n}개의 선택을 해제했습니다.",
    "auto_apply_reg": "정합 메모로 입력 ({n})",
    "auto_h_move": "이동 후보",
    "auto_h_reg": "정합(회전) 정보",
    "auto_h_check": "직접 확인",
    "auto_r_reference_he": "기준 H&E",
    "auto_r_empty_file": "빈 파일 (0 bytes)",
    "auto_r_negative_control": "음성 대조 (neg, -)",
    "auto_r_duplicate_he": "중복 H&E",
    "auto_r_duplicate_stain": "중복 염색",
    "auto_r_he_differs": "염색과 다른 H&E",
    "auto_r_rotated": "회전·반전된 염색 슬라이드",
    "auto_r_unlike_he": "H&E와 모양이 다름",
    "auto_r_orientation_unsure": "방향 불확실",
    "auto_r_no_tissue": "조직을 찾지 못함",
    "auto_r_no_thumbnail": "썸네일 없음",
    "auto_r_analysis_error": "분석 오류",
    "auto_r_second_set": "별도 세트의 H&E",
    "auto_r_check": "H&E와 모양이 다름 / 조직 없음",
    "auto_s_reference_he": "기준",
    "auto_s_empty_file": "이동? 빈 파일",
    "auto_s_negative_control": "이동? 음성 대조",
    "auto_s_duplicate_he": "이동? 중복 H&E",
    "auto_s_duplicate_stain": "이동? 중복 염색",
    "auto_s_he_differs": "이동? 다른 H&E",
    "auto_s_unlike_he": "확인? 모양 다름",
    "auto_s_orientation_unsure": "확인? 방향",
    "auto_s_no_tissue": "확인? 조직 없음",
    "auto_s_no_thumbnail": "확인? 썸네일 없음",
    "auto_s_analysis_error": "확인?",
    "auto_s_second_set": "기준 2",
    "auto_tip_empty_file": "복사가 끝나지 않아 크기가 0인 파일입니다. 원본에서 다시 복사해야 합니다.",
    "auto_tip_negative_control": "파일 이름에 neg 또는 괄호 안 '-' 가 있는 음성 대조 슬라이드입니다 (예: \"ALK,neg\", \"PD-L1(22C3-)\"). 짝이 되는 양성 슬라이드는 남습니다.",
    "auto_tip_duplicate_he": "같은 절편으로 보이는 H&E 중 염색 슬라이드와 가장 잘 맞는 1장(기준)을 뺀 나머지입니다.",
    "auto_tip_duplicate_stain": "같은 염색이 2장 이상일 때 기준 H&E와 덜 맞는 쪽입니다.",
    "auto_tip_he_differs": "기준 H&E와도, 염색 슬라이드와도 모양이 맞지 않는 H&E입니다 (다른 절편·다른 깊이).",
    "auto_tip_rotated": "기준 H&E에 맞추려면 돌리거나 뒤집어야 하는 슬라이드입니다. 각도는 5° 단위 추정값이며, "
                        "이미 직접 표시한 슬라이드의 메모는 바꾸지 않습니다.",
    "auto_tip_check": "프로그램이 판단하지 못한 슬라이드입니다. [자동 제안만] 보기에서 직접 확인하세요.",
    "auto_tip_second_set": "기준 H&E와 다른 절편이면서 염색 2장 이상과 더 잘 맞는 H&E입니다. G(그룹 지정)로 묶을 후보입니다.",

    # ---- svs_deid ----
    "deid_title": "SVS 메타데이터 비식별 도구",
    "folder": "폴더",
    "scan": "스캔 (F5)",
    "col_file": "파일",
    "col_label": "Label",
    "col_pages": "Pages",
    "col_result": "결과",
    "box_date": "검사 날짜 (Date)",
    "box_remove": "함께 제거할 항목",
    "box_extra": "추가 삭제 항목 (쉼표 구분)",
    "box_run": "실행",
    "date_ym": "YYYY-MM  (일자 삭제, 권장)",
    "date_ymd": "YYYY-MM-DD",
    "date_yymd": "YY-MM-DD",
    "date_y": "YYYY  (연도만)",
    "date_drop": "Date 항목 삭제",
    "date_keep": "변경 안 함",
    "sample_drop": "예: {s}  ->  (항목 삭제)",
    "sample_fmt": "예: {s}  ->  {out}",
    "sample_keep": "예: {s}  ->  {s} (그대로)",
    "rm_time": "Time, Time Zone (스캔 시각)",
    "rm_ids": "ScanScope ID, Rack, Slide (장비/위치)",
    "rm_label": "Label 이미지 (검체번호 인쇄됨)",
    "rm_macro": "Macro 이미지 (유리슬라이드 사진)",
    "backup": "원본 .bak 백업 (디스크 2배 필요)",
    "sel_only": "선택한 파일만 처리",
    "preview_btn": "미리보기 (변경 없음)",
    "apply_btn": "적용 (파일 수정)",
    "log": "로그",
    "deid_start_hint": "폴더를 선택하고 [스캔]을 누르세요.",
    "deid_no_folder": "폴더를 찾을 수 없습니다:\n{path}",
    "deid_scan_head": "=== 스캔: {path}  ({n} 파일) ===",
    "deid_scan_done": "스캔 완료: {n} 파일, Label 이미지 보유 {label}",
    "deid_scan_status": "{n} 파일 스캔 완료 (Label 이미지 보유: {label})",
    "deid_no_files": "처리할 파일이 없습니다.",
    "deid_pick_items": "변경할 항목을 선택하세요.",
    "deid_notice": "알림",
    "deid_confirm_title": "적용 확인",
    "deid_confirm_head": "{n}개 파일을 수정합니다. 되돌릴 수 없습니다.\n",
    "deid_confirm_date": "  Date  : {v}",
    "deid_confirm_remove": "  삭제  : {v}",
    "deid_confirm_label": "  Label 이미지 삭제 (픽셀 0으로 덮어씀)",
    "deid_confirm_macro": "  Macro 이미지 삭제 (픽셀 0으로 덮어씀)",
    "deid_confirm_backup": "  백업  : {v}",
    "deid_backup_on": "생성함",
    "deid_backup_off": "생성 안 함",
    "deid_run_head": "=== {mode}: {n} 파일 ===",
    "deid_mode_apply": "적용",
    "deid_mode_preview": "미리보기 (변경 없음)",
    "deid_opt_date": "    검사 날짜 : {v}",
    "deid_opt_remove": "    삭제 항목 : {v}",
    "deid_opt_images": "    Label 이미지 : {label}    Macro 이미지 : {macro}",
    "deid_opt_backup": "    백업 : {v}",
    "deid_removed": "제거",
    "deid_kept": "유지",
    "deid_none": "(없음)",
    "deid_done": "{mode} 완료: {n}개 변경",
    "deid_done_fail": ", {n}개 실패",
    "deid_done_dry": " (아직 파일은 수정되지 않았습니다)",
    "deid_recheck_fail": "재확인 실패: {e}",
    "deid_complete": "완료",
    "deid_close_busy": "작업이 진행 중입니다. 정말 종료하시겠습니까?",
    "deid_no_desc": "ImageDescription 없음",
    "deid_row_nochange": "변경 없음",
    "deid_mode_apply_s": "적용",
    "deid_mode_preview_s": "미리보기",
    "con_start_time": "시작 시각: {v}",
    "con_start_folder": "시작 폴더: {v}",
    "con_no_folder": "폴더가 지정되지 않았습니다. 창에서 [찾아보기...]로 폴더를 선택하세요.",
    "con_unexpected": "!! 예기치 않은 오류가 발생했습니다:",
    "con_report": "이 내용을 복사해서 알려주시면 원인을 찾을 수 있습니다.",
    "con_press_enter": "Enter 키를 누르면 창이 닫힙니다...",
    "con_quit": "프로그램을 종료합니다. 기록은 다음 파일에 저장되었습니다:",
},

# =============================================================== English
"en": {
    # ---- shared ----
    "language": "Language",
    "browse": "Browse...",
    "cancel": "Cancel",
    "close_confirm_title": "Confirm exit",
    "none": "no",
    "yes_have": "yes",

    # ---- wsi_review: toolbar ----
    "app_title": "WSI Thumbnail Review",
    "src_folder": "Source",
    "dst_folder": "Move to",
    "rescan": "Rescan (F5)",
    "move_sel": "Move selected (Enter)",
    "undo_btn": "Undo (Ctrl+Z)",
    "group_btn": "Group (G)",
    "sort": "Sort",
    "size": "Size",
    "find_name": "Find by name",
    "clear": "Clear",
    "adjust_title": "③ Display",
    "adjust_note": "set this first so faint slides show · view only, files are never changed",
    "saturation": "Saturation",
    "gamma": "Gamma",
    "gamma_hint": "(lower = darker)",
    "reset": "Reset",
    "faint_preset": "Faint slides",
    "zoom_reset": "Reset zoom (0)",
    "unpin": "Unpin",
    "pick_slide": "(select a slide)",
    "pin_none": "Pinned reference: none (press P)",
    "pin_on": "Pinned: {name}{hidden}   (same zoom as above)",
    "pin_hidden": "  [hidden by filter]",
    "zoom_pct": "   [zoom {pct:.0f}%]",

    # ---- sorts ----
    "sort_name": "Name",
    "sort_name_desc": "Name (Z→A)",
    "sort_mtime_asc": "Modified (oldest)",
    "sort_mtime_desc": "Modified (newest)",
    "sort_size_asc": "Size (smallest)",
    "sort_size_desc": "Size (largest)",

    # ---- wsi_review: status ----
    "pick_src": "Choose a source folder — click [Browse...] or type a path and press F5.",
    "folder_missing": "Folder not found: {path}",
    "folder_missing_title": "Folder not found",
    "folder_missing_msg": "Source folder not found:\n{path}",
    "scanning": "{n} files found. Reading thumbnails...",
    "plan": "{cached} thumbnails cached, {missing} to extract ...",
    "loading": "Reading thumbnails... {done}/{total}",
    "ready": "{n} slides ready in {sec:.1f}s ({cached} from cache, {fresh} newly extracted",
    "ready_err": ", {errs} errors)",
    "ready_hint": "   Ctrl+Click/Space=select  Enter=move  P=pin  Ctrl+Z=undo",
    "shown": "showing {shown} / {total}",
    "hidden_n": " ({n} hidden)",
    "sel_count": "{n} selected of {total}",
    "sel_hidden": "  ({n} of them are hidden by the filter but will still be moved)",
    "sel_hint": "   Enter = move selected",
    "size_status": "Thumbnail size: {px}px, {cols} per row",
    "busy": "Please wait for the previous operation to finish.",
    "no_pin": "No slide is pinned.",
    "unpinned": "Unpinned: {name}",

    # ---- wsi_review: move ----
    "nothing_selected": "Nothing selected (Ctrl+Click or Space to select).",
    "set_dst_first": "Set a 'Move to' folder first.",
    "same_folder": "The target folder is the same as the source folder.",
    "error": "Error",
    "diff_drive_title": "Different drive",
    "diff_drive_msg": "Source and target are on different drives, so files will be copied and "
                      "then deleted — very slow for multi-GB slides.\n\nContinue?",
    "moving": "Moving {n} file(s) → {dst}",
    "move_failed": "Move failed",
    "moved": "Moved {n} file(s). {left} remaining.  (Ctrl+Z to undo)",
    "close_busy_move": "A file move is still running. Exit anyway?",
    "nothing_undo": "Nothing to undo.",
    "undoing": "Undoing {what}... {n} file(s)",
    "undo_move": "move",
    "undo_rename": "rename",
    "undo_failed": "Undo failed",
    "undo_done": "Undo complete: {n} file(s)",
    "undo_exists": "a file with the original name already exists, not overwritten: {path}",
    "undo_left": "{n} file(s) could not be restored. Fix the cause and press Ctrl+Z to try again.",
    "log_locked": "The log file could not be opened, so nothing was done (all files are unchanged):\n"
                  "{path}\n({err})\n\nIf this file is open in another program (Excel etc.), close it "
                  "and try again.",
    "worker_error": "The operation stopped on an unexpected error: {err}\n"
                    "(only the files handled before it were changed - details in wsi_review.log)",

    # ---- wsi_review: group rename ----
    "group_pick_first": "Select the files to group first (Ctrl+Click or Space).",
    "name_format_title": "Filename format",
    "name_format_msg": "These names have no comma-separated block field, so they cannot be "
                       "grouped:\n\n{names}",
    "renaming": "Renaming {n} file(s)...",
    "rename_failed": "Rename failed",
    "rename_exists": "{name}: a file with that name already exists",
    "rename_done": "Renamed {n} file(s) (selection cleared). Sort by name and each group stays "
                   "together.  (Ctrl+Z to undo)",
    "dlg_group_title": "Group — tie matching slides together",
    "dlg_group_info": "Ties an H&E slide to the IHC section it actually lines up with.\n"
                      "A tag is added to the block field, so sorting by name keeps the pair "
                      "side by side.",
    "dlg_suffix": "Tag to append to the block:",
    "dlg_suffix_hint": "(leave empty to remove the tag)",
    "dlg_apply": "Rename",
    "dlg_no_change": "(no change)",
    "dlg_exists": "[name already taken]",
    "dlg_no_block": "no block field — cannot rename",
    "dlg_dup": "[same new name as another selected file]",
    "dlg_bad_suffix": "The tag contains characters that cannot be used: comma (,), two dots (..), "
                      "< > : \" / \\ | ? *",
    "dlg_clearing": "\nThe tag is empty, so existing group tags will be removed.\n",

    # ---- wsi_review: toolbar layout, folder check, help (v1.1 GUI) ----
    "step_src": "① Source",
    "step_dst": "② Move to",
    "hint_src_empty": "Choose the source folder first — [Browse...] or type a path and press Enter",
    "hint_src_missing": "Folder not found — check the path",
    "hint_src_rescan": "Press Enter or F5 to scan this folder",
    "hint_dst_empty": "Choose where rejected slides go — they are moved into this folder",
    "hint_dst_same": "Same as the source folder — choose a different one",
    "hint_dst_file": "This is a file, not a folder — choose another path",
    "hint_dst_new": "Does not exist yet — created on the first move",
    "hint_dst_drive": "Different drive from the source — moves are copy + delete (slow)",
    "dst_not_folder": "The 'Move to' path is a file, not a folder.",
    "dst_set": "Move to: {path}",
    "grp_files": "Files",
    "grp_view": "View",
    "grp_find": "Find by name (Ctrl+F)",
    "pill_none": "none selected",
    "pill_sel": "{n} selected",
    "pill_sel_hidden": "{n} selected ({h} hidden)",
    "adjust_btn": "③ Display",
    "help_btn": "Shortcuts (F1)",
    "tip_browse_src": "Pick the folder with the slides (.svs) to review. It is scanned right away.",
    "tip_browse_dst": "Rejected slides are moved here. It may not exist yet (created on the first move).",
    "tip_rescan": "Read the source folder again (F5)",
    "tip_sel": "Number of selected slides (red border)\nCtrl+Click / Space = select,  "
               "Shift+Click = range,  Ctrl+A = all,  Esc = clear",
    "tip_move": "Move the selected slides to the 'Move to' folder (Enter or M)\n→ {dst}\n"
                "Undo with Ctrl+Z; every move is written to move_log.csv.",
    "tip_move_nodst": "(no 'Move to' folder yet)",
    "tip_group": "Tie the selected H&E / IHC slides into one group (block A → A_1)",
    "tip_undo": "Undo the last move or rename",
    "tip_size": "Thumbnail size — drag · Ctrl+wheel over the grid · + / − keys",
    "tip_adjust": "Show / hide the saturation and gamma row. Display only — files are never changed.\n"
                  "● = a correction is active",
    "tip_find": "Type part of a file name to filter at once.\nEnter or Esc = back to the grid",
    "tip_help": "All keyboard shortcuts (F1)",
    "empty_pick_src": "① Choose the source folder first\n\nClick [Browse...] above, or type a path and press Enter",
    "empty_src_missing": "Source folder not found\n{path}\n\nCheck the path or pick it again with [Browse...]",
    "empty_no_files": "No slide files (.svs / .tif) in this folder\n{path}",
    "empty_filtered": "No file matches '{q}'\n\nPress [Clear] to show everything",
    "help_title": "Keyboard shortcuts",
    "help_close": "Close",
    "help_body": "#Selecting\n"
                 "Click|show large (does not select)\n"
                 "Ctrl+Click · Space|select / deselect (red border)\n"
                 "Shift+Click|select a range\n"
                 "Ctrl+A · Esc|select all · clear selection\n"
                 "← → ↑ ↓ · Home/End · PgUp/PgDn|move between slides\n"
                 "#Files\n"
                 "Enter · M|move the selected files to the 'Move to' folder\n"
                 "Ctrl+Z|undo the last move / rename\n"
                 "G|group the selected files (block A → A_1)\n"
                 "R · Shift+R|flag / unflag 'needs registration' · flag with a note\n"
                 "Ctrl+R|show flagged pairs only\n"
                 "Ctrl+E|export the review records (XLSX + CSV)\n"
                 "#Compare · preview\n"
                 "P|pin for comparison (P again on the same slide = release)\n"
                 "Shift+P|release the pin\n"
                 "Wheel · drag · double-click|preview zoom · pan · reset\n"
                 "0|reset preview zoom\n"
                 "#View · folders\n"
                 "+ / − · Ctrl+wheel|thumbnail size\n"
                 "Ctrl+F|find by name\n"
                 "F5|rescan the source folder\n"
                 "F1 · ?|this help",
    "help_note": "While the cursor is in a path or find box, the one-key shortcuts (M, P, G, Enter, ...) "
                 "are off. Press Esc or click a thumbnail to turn them back on.",
    # ---- wsi_review: registration flag / export ----
    "reg_btn": "Flag REG (R)",
    "reg_note_btn": "REG note (Shift+R)",
    "reg_only_mi": "REG only (Ctrl+R)",
    "reg_tag": "REG",
    "tip_reg": "Flag the selected slides (else the focused one) as 'needs registration'.\nFlag the stained slide that does not line up with its H&E. Press again to unflag.",
    "tip_reg_note": "Flag with a note (rotate 180, flip...)",
    "tip_reg_only": "Show only flagged slides and their partners in the same block",
    "tip_export": "Save the remaining slides, the moved slides, the registration flags and\nthe rename history as one .xlsx plus CSV files in the source folder",
    "export_btn": "Export (Ctrl+E)",
    "reg_badge_pair": "REG pair",
    "reg_nothing": "Nothing to flag (click a slide to focus it, or Ctrl+Click to select).",
    "reg_on": "Flagged for registration: {name}{more}   (Shift+R = note, R = unflag)",
    "reg_off": "Registration flag removed: {name}{more}",
    "reg_more": " +{n} more",
    "reg_noted": "Note saved: {name}{more} → {note}",
    "reg_count": "   ·  REG {n}",
    "reg_only_on": "   [flagged pairs only]",
    "reg_save_failed": "Could not save {path} (flags are kept for this session only): {e}",
    "reg_dlg_title": "Registration note",
    "reg_dlg_info": "Flag {n} slide(s) as 'needs registration later'.\n"
                    "Partner slides (same accession + block, group tag included) are listed with it "
                    "in the export.",
    "reg_dlg_note": "Note:",
    "reg_dlg_presets": "Quick add (click or Ctrl+1..5, combinable):",
    "reg_dlg_save": "Save (Enter)",
    "reg_dlg_remove": "Remove flag",
    "export_need_src": "Choose and scan a source folder first.",
    "export_done": "Exported: {path}",
    "export_done_title": "Export complete",
    "export_done_msg": "Created these files in {dir}:\n\n{files}\n{notes}\nOpen the folder?",
    "export_notes": "\nNotes:\n{notes}\n",
    "export_failed": "Export failed",
    "export_failed_msg": "Cannot write to:\n{dir}\n\n{e}\n\nPlease choose another folder.",
    "export_pick_dir": "Choose a folder for the export",
    "exp_note_no_dst": "No 'Move to' folder is set, so the excluded sheet is empty.",
    "exp_note_no_move_log": "No move_log.csv in the 'Move to' folder, so the excluded sheet is empty: {path}",
    "exp_note_log_unreadable": "Could not read the log file: {path} ({e})",
    "exp_note_flags_unreadable": "Could not read review_flags.csv: {e}",
    "exp_note_not_loaded": "{n} thumbnail(s) were still loading; their 'thumbnail' column says 'not loaded yet'.",

    # ---- automatic suggestions ----
    "auto_btn": "Auto suggest (Ctrl+T)",
    "tip_auto": "Compare the tissue shapes on the thumbnails block by block and propose\nslides to move (empty files, duplicate H&E, duplicate stains) and rotations.\nNothing is moved automatically.",
    "auto_only_mi": "Suggestions only",
    "tip_auto_only": "Show only the blocks (all H&E and stains) that hold a selected slide; with nothing selected, every block with a suggestion",
    "auto_tag": "auto",
    "auto_fit": "fit {score:.2f}",
    "auto_running": "Analysing… {done}/{total}",
    "auto_done": "Analysis finished: {n} suggestions ({sec:.0f} s). Pick a category in the Auto suggest window.",
    "auto_failed": "Analysis failed: {e}",
    "auto_selected": "Selected {n} × {what}. Check them, then press Enter to move (Ctrl+click removes one, Esc clears).",
    "auto_reg_done": "Wrote {n} rotation note(s) to the registration flags.",
    "auto_dlg_title": "Auto suggest",
    "auto_dlg_info": "Tissue outline and density on the thumbnails, compared inside each accession + block. "
                     "These are proposals only: press Select, check the slides in the grid and move them yourself (Enter). "
                     "Round tissue, very small tissue and slides with control tissue can be judged wrongly.",
    "auto_run": "Analyse",
    "auto_rerun": "Analyse again",
    "auto_none": "Not analysed yet (6-10 min for 7,000 slides; you can keep working).",
    "auto_have": "{n} suggestions (saved as auto_suggest.csv in the source folder)",
    "auto_dlg_close": "Close",
    "auto_select": "Select",
    "auto_deselect": "Clear",
    "auto_deselected": "Cleared the selection of {n} × {what}.",
    "auto_apply_reg": "Write as registration notes ({n})",
    "auto_h_move": "Candidates to move",
    "auto_h_reg": "Registration (rotation)",
    "auto_h_check": "Check by eye",
    "auto_r_reference_he": "reference H&E",
    "auto_r_empty_file": "empty file (0 bytes)",
    "auto_r_negative_control": "negative control (neg, -)",
    "auto_r_duplicate_he": "duplicate H&E",
    "auto_r_duplicate_stain": "duplicate stain",
    "auto_r_he_differs": "H&E unlike the stains",
    "auto_r_rotated": "rotated / mirrored stained slides",
    "auto_r_unlike_he": "shape unlike the H&E",
    "auto_r_orientation_unsure": "orientation unsure",
    "auto_r_no_tissue": "no tissue found",
    "auto_r_no_thumbnail": "no thumbnail",
    "auto_r_analysis_error": "analysis error",
    "auto_r_second_set": "H&E of a separate set",
    "auto_r_check": "shape unlike the H&E / no tissue",
    "auto_s_reference_he": "ref",
    "auto_s_empty_file": "move? empty",
    "auto_s_negative_control": "move? neg ctrl",
    "auto_s_duplicate_he": "move? dup H&E",
    "auto_s_duplicate_stain": "move? dup stain",
    "auto_s_he_differs": "move? other H&E",
    "auto_s_unlike_he": "check? shape",
    "auto_s_orientation_unsure": "check? pose",
    "auto_s_no_tissue": "check? no tissue",
    "auto_s_no_thumbnail": "check? no thumb",
    "auto_s_analysis_error": "check?",
    "auto_s_second_set": "ref 2",
    "auto_tip_empty_file": "The copy never finished and the file has no content. Copy it again from the original.",
    "auto_tip_negative_control": "Negative-control slides, by file name: neg, or a '-' inside brackets (\"ALK,neg\", \"PD-L1(22C3-)\"). The stained mate stays.",
    "auto_tip_duplicate_he": "H&E slides that look like the same section, minus the one that fits the stains best (the reference).",
    "auto_tip_duplicate_stain": "Where one stain exists twice or more: the copies that fit the reference H&E less well.",
    "auto_tip_he_differs": "An H&E that fits neither the reference H&E nor the stains (another section or level).",
    "auto_tip_rotated": "Slides that must be turned or mirrored to lie like the reference H&E. Angles are estimates in 5° steps; "
                        "notes on slides you flagged yourself are not changed.",
    "auto_tip_check": "Slides the program could not judge. Look at them with 'Suggestions only'.",
    "auto_tip_second_set": "An H&E from another section that fits two or more stains better - a candidate for G (group).",

    # ---- svs_deid ----
    "deid_title": "SVS Metadata De-identification",
    "folder": "Folder",
    "scan": "Scan (F5)",
    "col_file": "File",
    "col_label": "Label",
    "col_pages": "Pages",
    "col_result": "Result",
    "box_date": "Scan date (Date)",
    "box_remove": "Also remove",
    "box_extra": "Extra keys to delete (comma separated)",
    "box_run": "Run",
    "date_ym": "YYYY-MM  (drop the day, recommended)",
    "date_ymd": "YYYY-MM-DD",
    "date_yymd": "YY-MM-DD",
    "date_y": "YYYY  (year only)",
    "date_drop": "Delete the Date key",
    "date_keep": "Leave unchanged",
    "sample_drop": "e.g. {s}  ->  (key removed)",
    "sample_fmt": "e.g. {s}  ->  {out}",
    "sample_keep": "e.g. {s}  ->  {s} (unchanged)",
    "rm_time": "Time, Time Zone (scan time)",
    "rm_ids": "ScanScope ID, Rack, Slide (scanner / position)",
    "rm_label": "Label image (specimen ID is printed on it)",
    "rm_macro": "Macro image (photo of the whole glass slide)",
    "backup": "Back up originals as .bak (needs 2x disk)",
    "sel_only": "Only the selected files",
    "preview_btn": "Preview (no changes)",
    "apply_btn": "Apply (write to files)",
    "log": "Log",
    "deid_start_hint": "Choose a folder and press [Scan].",
    "deid_no_folder": "Folder not found:\n{path}",
    "deid_scan_head": "=== Scan: {path}  ({n} files) ===",
    "deid_scan_done": "Scan complete: {n} files, {label} with a label image",
    "deid_scan_status": "{n} files scanned ({label} carry a label image)",
    "deid_no_files": "No files to process.",
    "deid_pick_items": "Choose at least one thing to change.",
    "deid_notice": "Notice",
    "deid_confirm_title": "Confirm apply",
    "deid_confirm_head": "{n} file(s) will be modified. This cannot be undone.\n",
    "deid_confirm_date": "  Date   : {v}",
    "deid_confirm_remove": "  Remove : {v}",
    "deid_confirm_label": "  Delete the label image (pixels overwritten with zeros)",
    "deid_confirm_macro": "  Delete the macro image (pixels overwritten with zeros)",
    "deid_confirm_backup": "  Backup : {v}",
    "deid_backup_on": "yes",
    "deid_backup_off": "no",
    "deid_run_head": "=== {mode}: {n} files ===",
    "deid_mode_apply": "Apply",
    "deid_mode_preview": "Preview (no changes)",
    "deid_opt_date": "    Scan date : {v}",
    "deid_opt_remove": "    Removing  : {v}",
    "deid_opt_images": "    Label image : {label}    Macro image : {macro}",
    "deid_opt_backup": "    Backup : {v}",
    "deid_removed": "remove",
    "deid_kept": "keep",
    "deid_none": "(none)",
    "deid_done": "{mode} complete: {n} file(s) changed",
    "deid_done_fail": ", {n} failed",
    "deid_done_dry": " (no files have been modified yet)",
    "deid_recheck_fail": "re-read failed: {e}",
    "deid_complete": "done",
    "deid_close_busy": "An operation is still running. Exit anyway?",
    "deid_no_desc": "no ImageDescription",
    "deid_row_nochange": "no change",
    "deid_mode_apply_s": "Apply",
    "deid_mode_preview_s": "Preview",
    "con_start_time": "Started: {v}",
    "con_start_folder": "Start folder: {v}",
    "con_no_folder": "No folder given. Use [Browse...] in the window to pick one.",
    "con_unexpected": "!! An unexpected error occurred:",
    "con_report": "Copy this text and send it along so the cause can be found.",
    "con_press_enter": "Press Enter to close this window...",
    "con_quit": "Closing. The log has been saved to:",
},
}
