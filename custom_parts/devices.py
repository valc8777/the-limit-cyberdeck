"""Every device that gets a printed holder: name, frame, size (long, wide, tall) in mm.

source: "maker" = from the maker or a design file, "listing" = shop listing, "guess" = height or size guessed.
"""
DEVICES = [
    # Main frame: four large
    ("hackrf", "large_radio_holder", (124, 80, 18), "guess"),       # the HackRF One's case; the Pro's is unpublished
    ("usb_hub", "large_radio_holder", (138, 51, 22.5), "maker"),
    ("alfa", "large_radio_holder", (85.3, 62, 24), "maker"),
    ("rtl_sdr", "large_radio_holder", (98, 27, 13), "guess"),        # 69 long, plus plugs
    # Main frame: nine small
    ("cynthion", "small_main_frame_holder", (72, 60, 15), "maker"),
    ("sonoff_zbdongle_p", "small_main_frame_holder", (87, 25.5, 13.5), "listing"),
    ("hdmi_capture", "small_main_frame_holder", (65, 30, 15), "listing"),
    ("panda_pau0f", "small_main_frame_holder", (70, 25, 21), "guess"),
    ("crazyradio", "small_main_frame_holder", (58, 16, 6.5), "maker"),
    ("usbc_splitter", "small_main_frame_holder", (33, 28, 11.5), "guess"),
    ("ft232h", "small_main_frame_holder", (38, 23, 4), "listing"),
    ("espkey", "small_main_frame_holder", (20, 16, 10), "guess"),
    ("ir_receiver", "small_main_frame_holder", (25.3, 17.7, 7.1), "listing"),
    # Lower frame: seventeen
    ("nanovna_h4", "lower_frame_holder", (133, 75, 18), "listing"),
    ("jtagulator", "lower_frame_holder", (152.5, 57.7, 13.4), "maker"),
    ("k18_rf_detector", "lower_frame_holder", (117, 56, 20), "listing"),
    ("lan_tap", "lower_frame_holder", (55, 55, 14), "guess"),
    ("pick_case", "lower_frame_holder", (152, 57, 20), "listing"),
    ("chipwhisperer_nano", "lower_frame_holder", (85, 55, 20), "guess"),
    ("uhf_reader", "lower_frame_holder", (105, 70, 11), "guess"),
    ("pomona_clip", "lower_frame_holder", (44, 11, 10), "guess"),
    ("logic_analyzer", "lower_frame_holder", (54.7, 27.4, 14.1), "listing"),
    ("usb_ethernet", "lower_frame_holder", (34, 19, 19), "guess"),
    ("purethermal_3", "lower_frame_holder", (28.9, 25.8, 12), "guess"),
    ("chameleon_ultra", "lower_frame_holder", (40, 24, 8), "listing"),
    ("pico_2_h", "lower_frame_holder", (52.3, 21, 12), "guess"),     # board from the maker; height with header pins guessed
    ("nrf52840_dongle_1", "lower_frame_holder", (46, 18, 4), "listing"),
    ("nrf52840_dongle_2", "lower_frame_holder", (46, 18, 4), "listing"),
    ("canable_2", "lower_frame_holder", (45, 16, 4), "guess"),
    ("lora_sx1262", "lower_frame_holder", (21, 17.8, 6), "guess"),
    # Back plate: four
    ("acr39u_reader", "back_plate_holder", (72.2, 69, 14.5), "maker"),
    ("basys3", "back_plate_holder", (122, 71, 30), "guess"),
    ("machina_pick_gun", "back_plate_holder", (215, 35, 35), "listing"),
    ("ant500", "back_plate_holder", (200, 12, 12), "guess"),
    # Keyboard frame: four devices on top; the 5 V splitter and two small USB hubs hang under it
    ("trackpad", "keyboard_tier_holder", (86, 75, 13), "maker"),      # Perixx PERIPAD-501 II; its cable leaves the right-hand end
    ("proxmark3_easy", "keyboard_tier_holder", (86.6, 54, 15.8), "listing"),      # on top, because it reads cards only from a few cm
    ("usb_gps", "keyboard_tier_holder", (30, 30, 8), "guess"),                     # on top, for a clearer view of the sky
    ("tigard", "keyboard_tier_holder", (46, 46, 12), "guess"),       # board from the maker; height guessed
    ("switch_hub", "keyboard_tier_holder", (85, 56, 9), "maker"),    # UUGear MEGA4: four USB ports, each one's power switched by software. Hangs under the frame
    ("mini_hub", "keyboard_tier_holder", (31.6, 20.4, 4.8), "listing"),      # Adafruit CH334F 4-port hub board, cables soldered on. Hangs under the frame
    ("power_splitter", "keyboard_tier_holder", (32, 20, 17), "guess"),   # two 5-way lever connectors, stacked: the 5 V splitter
]
SIZE = {n: s for n, _, s, _ in DEVICES}
FAMILY = {n: f for n, f, _, _ in DEVICES}
SOURCE = {n: q for n, _, _, q in DEVICES}
