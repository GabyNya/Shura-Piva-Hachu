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
	# Full-bleed illustrated kitchen: interface follows the approved reference layout.
	var bg := TextureRect.new()
	bg.texture = load("res://assets/backgrounds/kitchen_pixel.png")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)

	var vignette := ColorRect.new()
	vignette.color = Color(0.035, 0.012, 0.04, 0.10)
	vignette.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(vignette)

	# Top-left character card.
	var profile := PanelContainer.new()
	profile.position = Vector2(12, 10)
	profile.custom_minimum_size = Vector2(245, 76)
	profile.add_theme_stylebox_override("panel", _panel_style(Color(0.12, 0.035, 0.085, 0.88)))
	add_child(profile)
	var profile_row := HBoxContainer.new()
	profile_row.add_theme_constant_override("separation", 10)
	profile.add_child(profile_row)
	var portrait := TextureRect.new()
	portrait.texture = load("res://assets/characters/shura_portrait_pixel.png")
	shura = portrait
	portrait.custom_minimum_size = Vector2(62, 62)
	portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	profile_row.add_child(portrait)
	var profile_stats := VBoxContainer.new()
	profile_stats.add_theme_constant_override("separation", 2)
	profile_row.add_child(profile_stats)
	var name_label := _label("Шура", 20, Color("fff0e9"))
	profile_stats.add_child(name_label)
	var heart_label := _label("♥  100 / 100", 15, Color("ff769d"))
	profile_stats.add_child(heart_label)
	var friendship_label := _label("☺  %d / 10 дружби" % friendship, 13, Color("f4cb77"))
	friendship_label.name = "FriendshipLabel"
	profile_stats.add_child(friendship_label)

	# Currency strip at the top-right.
	var wallet := PanelContainer.new()
	wallet.position = Vector2(590, 12)
	wallet.custom_minimum_size = Vector2(285, 48)
	wallet.add_theme_stylebox_override("panel", _panel_style(Color(0.12, 0.035, 0.085, 0.91)))
	add_child(wallet)
	var wallet_row := HBoxContainer.new()
	wallet_row.add_theme_constant_override("separation", 12)
	wallet.add_child(wallet_row)
	coin_label = _label("🍺 %s" % str(int(coins)), 20, Color("fff0e9"))
	coin_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	wallet_row.add_child(coin_label)
	var gem_label := _label("♦ %d" % cherries, 19, Color("d9a1ff"))
	gem_label.name = "CherryLabel"
	wallet_row.add_child(gem_label)

	# Right-side actions, matching the reference's vertical stack.
	var actions := PanelContainer.new()
	actions.position = Vector2(790, 82)
	actions.custom_minimum_size = Vector2(158, 330)
	actions.add_theme_stylebox_override("panel", _panel_style(Color(0.10, 0.025, 0.075, 0.84)))
	add_child(actions)
	var action_box := VBoxContainer.new()
	action_box.add_theme_constant_override("separation", 7)
	actions.add_child(action_box)
	var actions_title := _label("ВЗАЄМОДІЯ", 14, Color("ffb4c8"))
	actions_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	action_box.add_child(actions_title)
	var beer := Button.new()
	beer.text = "Дати пиво"
	_set_pixel_icon(beer, 0)
	_style_button(beer)
	beer.pressed.connect(_give_beer)
	action_box.add_child(beer)
	var feed := Button.new()
	feed.text = "Годувати"
	_set_pixel_icon(feed, 2)
	_style_button(feed)
	feed.pressed.connect(_feed)
	action_box.add_child(feed)
	var play := Button.new()
	play.text = "Грати разом"
	_set_pixel_icon(play, 3)
	_style_button(play)
	play.pressed.connect(_tap_shura)
	action_box.add_child(play)
	var rest := Button.new()
	rest.text = "Відпочинок"
	_set_pixel_icon(rest, 6)
	_style_button(rest)
	rest.pressed.connect(_rest_shura)
	action_box.add_child(rest)
	var shop := Button.new()
	shop.text = "Магазин"
	_set_pixel_icon(shop, 4)
	_style_button(shop)
	shop.pressed.connect(_open_shop)
	action_box.add_child(shop)
	var achievements := Button.new()
	achievements.text = "Досягнення"
	_set_pixel_icon(achievements, 5)
	_style_button(achievements)
	achievements.pressed.connect(func(): _show_status("Досягнення Шури скоро відкриються." ))
	action_box.add_child(achievements)

	# Dialogue box at the lower-left.
	var dialogue := PanelContainer.new()
	dialogue.position = Vector2(24, 424)
	dialogue.custom_minimum_size = Vector2(360, 100)
	dialogue.add_theme_stylebox_override("panel", _panel_style(Color(0.075, 0.025, 0.07, 0.90)))
	add_child(dialogue)
	var dialogue_box := VBoxContainer.new()
	dialogue_box.add_theme_constant_override("separation", 4)
	dialogue.add_child(dialogue_box)
	var speaker := _label("Шура  ♡", 17, Color("ff769d"))
	dialogue_box.add_child(speaker)
	line_label = _label("«%s»" % last_line, 18, Color("fff0e9"))
	line_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	dialogue_box.add_child(line_label)
	status_label = _label("Тиха ніч на бабусиній кухні.", 12, Color("f4cb77"))
	dialogue_box.add_child(status_label)

	# Night clock / manual save at lower-right.
	var time_panel := PanelContainer.new()
	time_panel.position = Vector2(790, 458)
	time_panel.custom_minimum_size = Vector2(158, 58)
	time_panel.add_theme_stylebox_override("panel", _panel_style(Color(0.12, 0.035, 0.085, 0.91)))
	add_child(time_panel)
	var time_row := HBoxContainer.new()
	time_row.add_theme_constant_override("separation", 8)
	time_panel.add_child(time_row)
	var night := _label("☾ Ніч\n23:17", 16, Color("fff0e9"))
	time_row.add_child(night)
	var save := Button.new()
	save.text = "↻"
	_style_button(save)
	save.pressed.connect(_save_game)
	time_row.add_child(save)

func _set_pixel_icon(button: Button, cell: int) -> void:
	var atlas := AtlasTexture.new()
	atlas.atlas = load("res://assets/ui/ui_icons_pixel.png")
	atlas.region = Rect2(Vector2((cell % 4) * 64, int(cell / 4) * 64), Vector2(64, 64))
	button.icon = atlas
	button.add_theme_constant_override("icon_max_width", 28)

func _show_status(message: String) -> void:
	if is_instance_valid(status_label):
		status_label.text = message

func _give_beer() -> void:
	if coins < 25:
		_show_status("Шура хоче пива, але потрібно 25 пивкоїнів.")
		return
	coins -= 25
	friendship = mini(10, friendship + 1)
	last_line = "піва хачу. дякую ♥"
	if is_instance_valid(line_label):
		line_label.text = "«%s»" % last_line
	_show_status("Шура задоволено усміхається. Дружба +1.")
	_update_labels()

func _rest_shura() -> void:
	_show_status("Шура вмощується зручніше й заплющує очі.")
	last_line = "я вже сплю"
	if is_instance_valid(line_label):
		line_label.text = "«%s»" % last_line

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
 button.custom_minimum_size = Vector2(0, 39)
 button.add_theme_font_size_override("font_size", 14)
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
 style.shadow_color = Color(0.02, 0.005, 0.025, 0.65)
 style.shadow_size = 5
 style.shadow_offset = Vector2(0, 3)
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
 shura.texture = load("res://assets/characters/shura_portrait_pixel.png")
 last_line = LINES[randi() % LINES.size()]
 line_label.text = "«%s»  +%.0f" % [last_line, gain]
 _update_labels()
 await get_tree().create_timer(0.35).timeout
 if is_instance_valid(shura):
  shura.texture = load("res://assets/characters/shura_portrait_pixel.png")

func _feed() -> void:
 if coins < 12:
  status_label.text = "Потрібно 12 пивкоїнів на сушену рибку."
  return
 coins -= 12
 coins += 20
 if randi() % 8 == 0:
  cherries += 1
 shura.texture = load("res://assets/characters/shura_portrait_pixel.png")
 line_label.text = "«рибка хрумтить — душа радіє»"
 status_label.text = "Шура з'їла сушену рибку. +8 пивкоїнів!"
 _update_labels()
 await get_tree().create_timer(0.8).timeout
 if is_instance_valid(shura):
  shura.texture = load("res://assets/characters/shura_portrait_pixel.png")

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
  coin_label.text = "🍺 %s" % str(int(coins))
 var cherry := find_child("CherryLabel", true, false)
 if cherry is Label:
  cherry.text = "♦ %d" % cherries
 var friendship_node := find_child("FriendshipLabel", true, false)
 if friendship_node is Label:
  friendship_node.text = "☺  %d / 10 дружби" % friendship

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
