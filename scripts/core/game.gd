extends Control

const SAVE_PATH := "user://shura_save.json"
const BACKUP_PATH := "user://shura_save.bak"
const LINES := [
 "Пробач будь ласка", "мені страшно", "піва хачу", "я не кіт", "а чого перестав",
 "а", "шо", "я вже сплю", "я тільки час подивлюсь", "а риби сплять?",
 "відкривачка знову зникла", "це був стратегічний сон", "я прийшла по рибку",
 "не дивись так на холодильник", "у мене важливе питання до столу",
 "ще один ковточок і все", "хто вимкнув ніч?", "я майже прокинулась",
 "рибка хрумтить — душа радіє", "це не безлад, це атмосфера",
 "я тут головна. здається.", "не чіпай, воно затишне", "п'ять хвилин — це мінімум",
 "де моя чашка?", "я не заснула, я думаю", "план був хороший, але я втомилась",
 "можна я просто посиджу?", "у холодильника є новини?", "ой, я забула шо хотіла",
 "а можна без понеділка?"
]
var coins := 0.0
var cherries := 0
var total_taps := 0
var friendship := 1
var tap_power := 1.0
var passive_rate := 0.0
var last_saved := 0
var last_line := "піва хачу"
var shura: TextureRect
var status_label: Label
var coin_label: Label
var line_label: Label
var animation_timer := 0.0

func _ready() -> void:
 _load_game()
 _build_ui()
 _show_intro_if_needed()
 _update_labels()
 var timer := Timer.new()
 timer.wait_time = 1.0
 timer.timeout.connect(_tick)
 add_child(timer)
 timer.start()

func _notification(what: int) -> void:
 if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED:
  _save_game()

func _show_intro_if_needed() -> void:
 var cfg := ConfigFile.new()
 cfg.load("user://settings.cfg")
 if bool(cfg.get_value("game", "intro_seen", false)):
  return
 var intro := ConfirmationDialog.new()
 intro.title = "Шура: Піва хачу"
 intro.dialog_text = "Тисячоліттями людство шукало сенс життя...\n\nШура шукала відкривачку.\n\nПід час розробки цієї гри жодна Шура не постраждала. Доля рибок залишається невідомою."
 intro.ok_button_text = "Пробач будь ласка"
 intro.confirmed.connect(func():
  cfg.set_value("game", "intro_seen", true)
  cfg.save("user://settings.cfg")
 )
 add_child(intro)
 intro.popup_centered(Vector2i(470, 300))

func _build_ui() -> void:
	var bg := TextureRect.new()
	bg.texture = load("res://assets/backgrounds/kitchen_scene.svg")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var shade := ColorRect.new()
	shade.color = Color(0.055, 0.018, 0.045, 0.30)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 18)
	margin.add_theme_constant_override("margin_right", 18)
	margin.add_theme_constant_override("margin_top", 14)
	margin.add_theme_constant_override("margin_bottom", 14)
	add_child(margin)
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 14)
	margin.add_child(columns)
	var left := PanelContainer.new()
	left.custom_minimum_size.x = 180
	left.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_theme_stylebox_override("panel", _panel_style(Color(0.10, 0.035, 0.075, 0.88)))
	columns.add_child(left)
	var left_box := VBoxContainer.new()
	left_box.add_theme_constant_override("separation", 9)
	left.add_child(left_box)
	var portrait_title := _label("ШУРА", 24, Color("ffb4c8"))
	portrait_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	left_box.add_child(portrait_title)
	var portrait := TextureRect.new()
	portrait.texture = load("res://assets/characters/shura_portrait.svg")
	portrait.custom_minimum_size = Vector2(140, 175)
	portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	left_box.add_child(portrait)
	coin_label = _label("Пивкоїни: 0", 18, Color("fff0e9"))
	left_box.add_child(coin_label)
	var cherry_label := _label("Вишеньки: %d" % cherries, 16, Color("ff769d"))
	cherry_label.name = "CherryLabel"
	left_box.add_child(cherry_label)
	left_box.add_child(_label("Дружба: %d/10" % friendship, 16, Color("f4cb77")))
	var save := Button.new()
	save.text = "Зберегти"
	_style_button(save)
	save.pressed.connect(_save_game)
	left_box.add_child(save)
	var center := VBoxContainer.new()
	center.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	center.size_flags_vertical = Control.SIZE_EXPAND_FILL
	center.add_theme_constant_override("separation", 7)
	columns.add_child(center)
	var title := _label("ШУРА: ПІВА ХАЧУ", 26, Color("ffb4c8"))
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	center.add_child(title)
	var room := Control.new()
	room.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	room.size_flags_vertical = Control.SIZE_EXPAND_FILL
	center.add_child(room)
	shura = TextureRect.new()
	shura.texture = load("res://assets/characters/shura_idle.png")
	shura.visible = false
	shura.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shura.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	shura.anchor_left = 0.18
	shura.anchor_right = 0.82
	shura.anchor_top = 0.0
	shura.anchor_bottom = 1.0
	room.add_child(shura)
	var tap := Button.new()
	tap.text = "ПОГЛАДИТИ / ПІДТРИМАТИ ШУРУ"
	tap.custom_minimum_size.y = 46
	_style_button(tap)
	tap.pressed.connect(_tap_shura)
	center.add_child(tap)
	line_label = _label("«%s»" % last_line, 18, Color("fff0e9"))
	line_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	center.add_child(line_label)
	status_label = _label("Затишна кухня. Шура трохи сонна.", 14, Color("f4cb77"))
	status_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	center.add_child(status_label)
	var right := PanelContainer.new()
	right.custom_minimum_size.x = 180
	right.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right.add_theme_stylebox_override("panel", _panel_style(Color(0.10, 0.035, 0.075, 0.88)))
	columns.add_child(right)
	var right_box := VBoxContainer.new()
	right_box.add_theme_constant_override("separation", 10)
	right.add_child(right_box)
	var actions_title := _label("ВЗАЄМОДІЯ", 20, Color("ffb4c8"))
	actions_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	right_box.add_child(actions_title)
	var feed := Button.new()
	feed.text = "Погодувати"
	_style_button(feed)
	feed.pressed.connect(_feed)
	right_box.add_child(feed)
	var shop := Button.new()
	shop.text = "Крамниця"
	_style_button(shop)
	shop.pressed.connect(_open_shop)
	right_box.add_child(shop)
	var mood := _label("Шура сьогодні трохи сонна, але рада компанії.", 14, Color("fff0e9"))
	mood.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	right_box.add_child(mood)
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_box.add_child(spacer)
	right_box.add_child(_label("НІЧ • ЗАТИШНА КУХНЯ", 12, Color("f4cb77")))

func _label(value: String, size: int, color: Color) -> Label:
 var label := Label.new()
 label.text = value
 label.add_theme_font_size_override("font_size", size)
 label.add_theme_color_override("font_color", color)
 label.add_theme_color_override("font_shadow_color", Color(0.08, 0.02, 0.05, 0.9))
 label.add_theme_constant_override("shadow_offset_x", 2)
 label.add_theme_constant_override("shadow_offset_y", 2)
 return label

func _style_button(button: Button) -> void:
 button.add_theme_font_size_override("font_size", 17)
 button.add_theme_color_override("font_color", Color("fff0e9"))
 button.add_theme_color_override("font_hover_color", Color("ffb4c8"))
 button.add_theme_stylebox_override("normal", _panel_style(Color("541a32")))
 button.add_theme_stylebox_override("hover", _panel_style(Color("8d2347")))
 button.add_theme_stylebox_override("pressed", _panel_style(Color("381226")))

func _panel_style(color: Color) -> StyleBoxFlat:
 var style := StyleBoxFlat.new()
 style.bg_color = color
 style.border_color = Color("ff769d")
 style.set_border_width_all(2)
 style.set_corner_radius_all(8)
 style.content_margin_left = 10
 style.content_margin_right = 10
 style.content_margin_top = 8
 style.content_margin_bottom = 8
 return style

func _tap_shura() -> void:
 total_taps += 1
 var gain := tap_power
 if total_taps % 17 == 0:
  gain *= 5.0
  status_label.text = "КРИТИЧНЕ НАТИСКАННЯ! Шура здивована."
 else:
  status_label.text = "Шура: дякую... здається."
 coins += gain
 friendship = mini(10, 1 + int(total_taps / 15))
 shura.texture = load("res://assets/characters/shura_happy.png")
 last_line = LINES[randi() % LINES.size()]
 line_label.text = "«%s»  +%.0f" % [last_line, gain]
 _update_labels()
 await get_tree().create_timer(0.35).timeout
 if is_instance_valid(shura):
  shura.texture = load("res://assets/characters/shura_idle.png")

func _feed() -> void:
 if coins < 12:
  status_label.text = "Потрібно 12 пивкоїнів на сушену рибку."
  return
 coins -= 12
 coins += 20
 if randi() % 8 == 0:
  cherries += 1
 shura.texture = load("res://assets/characters/shura_eat.png")
 line_label.text = "«рибка хрумтить — душа радіє»"
 status_label.text = "Шура з'їла сушену рибку. +8 пивкоїнів!"
 _update_labels()
 await get_tree().create_timer(0.8).timeout
 if is_instance_valid(shura):
  shura.texture = load("res://assets/characters/shura_idle.png")

func _open_shop() -> void:
 var dialog := AcceptDialog.new()
 dialog.title = "Крамниця бабусиної кухні"
 dialog.dialog_text = "Покращення натискання: 50 пивкоїнів — +1 до сили.\nПасивний дохід: 100 пивкоїнів — +1/сек."
 dialog.add_button("Сила +1 (50)", true, "power")
 dialog.add_button("Дохід +1/сек (100)", true, "passive")
 dialog.custom_action.connect(func(action: String):
  if action == "power" and coins >= 50:
   coins -= 50
   tap_power += 1.0
   status_label.text = "Натискання стали сильнішими!"
  elif action == "passive" and coins >= 100:
   coins -= 100
   passive_rate += 1.0
   status_label.text = "Шура приноситиме монетки щосекунди."
  else:
   status_label.text = "Не вистачає пивкоїнів."
  _update_labels()
 )
 add_child(dialog)
 dialog.popup_centered(Vector2i(480, 260))

func _tick() -> void:
 coins += passive_rate
 _update_labels()
 animation_timer += 1.0
 if animation_timer >= 5.0:
  animation_timer = 0.0
  if randi() % 5 == 0:
   last_line = LINES[randi() % LINES.size()]
   line_label.text = "«%s»" % last_line
 if Time.get_unix_time_from_system() - last_saved > 15:
  _save_game()

func _update_labels() -> void:
 if is_instance_valid(coin_label):
  coin_label.text = "Пивкоїни: %s" % str(int(coins))
 var cherry := find_child("CherryLabel", true, false)
 if cherry is Label:
  cherry.text = "Вишеньки: %d" % cherries

func _save_game() -> void:
 var data := {"version": 1, "coins": coins, "cherries": cherries, "total_taps": total_taps, "friendship": friendship, "tap_power": tap_power, "passive_rate": passive_rate, "saved_at": int(Time.get_unix_time_from_system())}
 if FileAccess.file_exists(SAVE_PATH):
  var old := FileAccess.open(SAVE_PATH, FileAccess.READ)
  if old:
   var backup := FileAccess.open(BACKUP_PATH, FileAccess.WRITE)
   if backup:
    backup.store_string(old.get_as_text())
    backup.close()
   old.close()
 var temp := FileAccess.open(SAVE_PATH + ".tmp", FileAccess.WRITE)
 if temp:
  temp.store_string(JSON.stringify(data))
  temp.flush()
  temp.close()
  DirAccess.rename_absolute(SAVE_PATH + ".tmp", SAVE_PATH)
 last_saved = int(Time.get_unix_time_from_system())

func _load_game() -> void:
 var path := SAVE_PATH if FileAccess.file_exists(SAVE_PATH) else BACKUP_PATH
 if not FileAccess.file_exists(path):
  last_saved = int(Time.get_unix_time_from_system())
  return
 var file := FileAccess.open(path, FileAccess.READ)
 if file == null:
  return
 var parsed = JSON.parse_string(file.get_as_text())
 file.close()
 if typeof(parsed) != TYPE_DICTIONARY:
  return
 coins = float(parsed.get("coins", 0))
 cherries = int(parsed.get("cherries", 0))
 total_taps = int(parsed.get("total_taps", 0))
 friendship = int(parsed.get("friendship", 1))
 tap_power = float(parsed.get("tap_power", 1))
 passive_rate = float(parsed.get("passive_rate", 0))
 var now := int(Time.get_unix_time_from_system())
 var elapsed := clampi(now - int(parsed.get("saved_at", now)), 0, 43200)
 coins += elapsed * passive_rate
 last_saved = now
