import network

wifi = network.WLAN(network.STA_IF)
wifi.active(True)

mac = wifi.config("mac")

print(":".join("{:02X}".format(b) for b in mac))
