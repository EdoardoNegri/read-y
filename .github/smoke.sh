P=com.edoardonegri.readY.test
timeout 90 adb install r.apk; adb shell settings put global hide_error_dialogs 1; sleep 60; adb logcat -c; adb logcat -b crash -c
timeout 90 adb shell am start -W -n $P/io.github.edoardonegri.ready.MainActivity | sed 's/^/CHECK /'; sleep 25
echo "CHECK pid $(timeout 30 adb shell pidof $P)"
timeout 90 adb exec-out screencap -p > s.png; convert s.png -resize 360x -quality 60 s.jpg; base64 -w800 s.jpg | nl -ba | sed 's/^ */IMG shelf /'
timeout 90 adb shell input keyevent KEYCODE_HOME; sleep 2; adb shell monkey -p $P -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep 5
echo "CHECK pid again $(adb shell pidof $P)"
timeout 90 adb logcat -d -b crash | head -30 | sed 's/^/CHECK crash /'
echo "CHECK alive $(timeout 20 adb shell getprop sys.boot_completed)"; timeout 30 adb logcat -d | grep -E "$P|edoardonegri" | grep -iE "died|crash|ANR|Displayed|fatal" | head | sed "s/^/CHECK log /"
