#!/bin/bash
# One-command workshop for the Body Trip videos (Linux, Python 3.13, CPU only, ~13 GB of disk, a few minutes).
#   bash body-trip-kit/setup.sh <work folder> <short project name>       e.g.  setup.sh "$SCRATCH" pz
# Result: <work>/venv (Blender as a Python module + picture and sound tools), <work>/ttsv + <work>/tts (narrator voice and
# speech checker), and <work>/<name>/ holding a working copy of the hiccup project (older episodes fill the gaps) to adapt. Safe to run again.
set -u
KIT="$(cd "$(dirname "$0")" && pwd)"; REPO="$(dirname "$KIT")"; W="$(mkdir -p "$1" && cd "$1" && pwd)"; N="${2:-pz}"; PY=$(command -v python3.13 || command -v python3)
mkdir -p "$W/$N/tex" "$W/$N/takes" "$W/$N/aud" "$W/$N/fin" "$W/$N/out" "$W/$N/deliver" "$W/tts/raw_voice" "$W/tts/raw_check" "$W/tts/cbm" "$W/tts/whm" "$W/log"
cp -n "$KIT/Anton.ttf" "$REPO"/sneeze-video/source/{core,hud,audio,blib}.py "$W/"
cp -n "$REPO"/hiccup-video/source/*.{py,sh,json,txt} "$W/$N/"   # newest episode first, everything below only fills the gaps
cp -n "$REPO"/pepper-video/source/*.{py,sh,json,txt} "$W/$N/"
cp -n "$REPO"/cavity-video/source/*.{py,sh,json,txt} "$W/$N/"
cp -n "$REPO"/fart-video/source/*.{py,sh,json,txt} "$W/$N/"
cp -n "$REPO"/brainfreeze-video/source/*.{py,sh,json,txt} "$W/$N/"
cp -n "$REPO"/mosquito-video/source/*.{py,sh,json,txt} "$W/$N/"
cp -n "$KIT"/tools/* "$REPO"/pimple-video/source/voice2/*.json "$REPO"/pimple-video/source/voice2/{lines,mkchoice,comp4}.py "$W/$N/"   # current narrator first
cp -n "$REPO"/pimple-video/source/*.{py,sh,json,txt} "$W/$N/"
cp -n "$REPO"/sneeze-video/source/*.{py,sh,json} "$KIT"/voice/ref_*.wav "$KIT"/voice/narrator_splinter.flac "$KIT/Anton.ttf" "$W/$N/"; cp -n "$KIT"/tex/* "$W/$N/tex/"
mkdir -p "$W/$N/moods"; cp -n "$KIT"/voice/moods/* "$W/$N/moods/"   # the narrator in nine moods: what he hears just before he speaks a line
sed -i "s#\b[smpbgcf]z/#$N/#g" "$W/$N"/*.py "$W/$N"/*.sh "$W/$N/moods/pick.json"
( [ -x "$W/venv/bin/python" ] || "$PY" -m venv "$W/venv"; "$W/venv/bin/pip" install -q --no-deps -r "$KIT/requirements-blender.txt" && echo ok ) > "$W/log/venv.log" 2>&1 &
( [ -x "$W/ttsv/bin/python" ] || "$PY" -m venv "$W/ttsv"; "$W/ttsv/bin/pip" install -q --no-deps -r "$KIT/requirements-voice.txt" && echo ok ) > "$W/log/ttsv.log" 2>&1 &
# Model files. They come out of public container images because the usual download host is not on the default network list.
# Only the named files are kept, nothing from the images is run, and each file must match the checksum its author published.
get() { ls "$3"/*"$4"* >/dev/null 2>&1 || "$PY" -I "$KIT/tools/fetch_layer.py" "$1" "$2" 'blobs/' "$3"; }
get terrajlz/chatterbox-tts sha256:49dd94eca6b346818e40ef2a08f6fe2786226e8e8d95d8ca68671a95a870f2ae "$W/tts/raw_voice" 914cb1696f47 > "$W/log/voice_model.log" 2>&1 &
get neosun/faster-whisper sha256:30b80befe754802684d63219592c134fa1accff43e2d84fd52ecab6f5e706556 "$W/tts/raw_check" e76620f83d5f > "$W/log/check_model.log" 2>&1 &
wait
bad=0
ln_ok() { f=$(ls "$1"/*"$2" 2>/dev/null | head -1); if [ ${#2} = 64 ]; then s=$(sha256sum "$f" 2>/dev/null | cut -d' ' -f1); else s=$( { printf 'blob %s\0' "$(stat -c %s "$f")"; cat "$f"; } 2>/dev/null | sha1sum | cut -d' ' -f1); fi
  if [ "$s" = "$2" ]; then ln -sfn "$f" "$3"; echo "verified $(basename "$3")"; else echo "PROBLEM: $(basename "$3") is missing or does not match its checksum"; bad=1; fi; }
ln_ok "$W/tts/raw_voice" 2b78103c654207393955e4900aac14a12de8ef25f4b09424f1ef91941f161d4e "$W/tts/cbm/s3gen.safetensors"
ln_ok "$W/tts/raw_voice" 914cb1696f47527fe8852ca8f1fe1fa63cb34f76f9c715e84e067b744dd0da81 "$W/tts/cbm/t3_cfg.safetensors"
ln_ok "$W/tts/raw_voice" f0921cab452fa278bc25cd23ffd59d36f816d7dc5181dd1bef9751a7fb61f63c "$W/tts/cbm/ve.safetensors"
ln_ok "$W/tts/raw_voice" 6552d70568833628ba019c6b03459e77fe71ca197d5c560cef9411bee9d87f4e "$W/tts/cbm/conds.pt"
ln_ok "$W/tts/raw_voice" abd07c710243ba89bf1b21780e7c37ddde92334e "$W/tts/cbm/tokenizer.json"
ln_ok "$W/tts/raw_check" e76620f83d5f5b69efd3d87e3dc180c1bd21df9fbebacfd4335e5e1efcc018da "$W/tts/whm/model.bin"
ln_ok "$W/tts/raw_check" 0351d1d6870005e865747b781b5d7c23ea0459cd "$W/tts/whm/config.json"
ln_ok "$W/tts/raw_check" 931c77a740890c46365c7ae0c9d350ba3cca908f "$W/tts/whm/preprocessor_config.json"
ln_ok "$W/tts/raw_check" 17456db595adc78a973f97d69d8cb50bc87c0b1c "$W/tts/whm/tokenizer.json"
ln_ok "$W/tts/raw_check" 0adcd01e7c237205d593b707e66dd5d7bc785d2d "$W/tts/whm/vocabulary.json"
for l in venv ttsv; do tail -1 "$W/log/$l.log" | grep -qx ok || { echo "PROBLEM: $l install, see $W/log/$l.log"; bad=1; }; done
"$W/venv/bin/python" -c "import bpy,cv2,PIL,scipy,pyloudnorm,soundfile,imageio_ffmpeg;print('Blender',bpy.app.version_string)" || bad=1
"$W/ttsv/bin/python" -c "import chatterbox.tts,faster_whisper,perth;assert perth.PerthImplicitWatermarker;print('voice tools ok')" 2>/dev/null || { echo 'PROBLEM: voice tools'; bad=1; }
# skies, rooms and skin maps for the mosquito scenes: made on this machine, nothing is downloaded
( cd "$W" && venv/bin/python "$N/hdri.py" && venv/bin/python "$N/mktex.py" && cd "$N" && ../venv/bin/python mkenv.py ) > "$W/log/tex.log" 2>&1; ls "$W/$N"/tex/envb_forest.hdr "$W/$N"/tex/skin_h.png >/dev/null 2>&1 || { echo "PROBLEM: skies or skin maps, see $W/log/tex.log"; bad=1; }
[ $bad = 0 ] && echo "READY: $W/$N" || { echo "NOT READY"; exit 1; }
