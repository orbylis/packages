#!/usr/bin/env python3
"""Generate the Orbylis Desktop brand art (three-arm spiral mark).

Geometry (512 canvas, origin at centre): pupil radius R0=112, rim radius R1=220.
Each arm is bounded by two Archimedean spirals that sweep S degrees from pupil to
rim; three identical arms are rotated 120 degrees. Usage: gen-assets.py [outdir]
"""
import math
import sys
from pathlib import Path

R0, R1, S, N = 112, 220, 150, 30

RAMPS = [("#DCC8FC", "#8B5CF6", "#4F46E5"),   # violet
         ("#7BA3F8", "#3B6FE8", "#2B2FB5"),   # blue
         ("#A99BFA", "#6D5BF0", "#3F37C0")]   # indigo
# "Orbylis" and "DESKTOP" in Outfit (SIL Open Font License 1.1) as outlines, so no font is needed to build or show them.
NAME_PATH = (
    "M194.09 86.77Q188.68 86.77 184.03 84.81Q179.39 82.85 175.9 79.38Q172.41 75.9 170.45 71.27Q168.5 66.6"
    "4 168.5 61.33Q168.5 55.99 170.44 51.4Q172.39 46.82 175.84 43.34Q179.3 39.87 183.92 37.94Q188.54 36.0"
    "2 193.95 36.02Q199.36 36.02 203.98 37.94Q208.59 39.87 212.08 43.34Q215.56 46.82 217.5 51.44Q219.44 5"
    "6.06 219.44 61.39Q219.44 66.72 217.5 71.34Q215.56 75.95 212.1 79.41Q208.65 82.87 204.04 84.82Q199.43"
    " 86.77 194.09 86.77ZM193.95 77.91Q198.66 77.91 202.18 75.81Q205.71 73.72 207.69 69.98Q209.68 66.24 2"
    "09.68 61.33Q209.68 57.67 208.54 54.66Q207.41 51.65 205.31 49.44Q203.21 47.24 200.34 46.06Q197.47 44."
    "87 193.95 44.87Q189.29 44.87 185.77 46.94Q182.24 49 180.25 52.71Q178.27 56.41 178.27 61.33Q178.27 65"
    " 179.41 68.07Q180.54 71.14 182.62 73.32Q184.69 75.5 187.59 76.71Q190.48 77.91 193.95 77.91ZM226.03 8"
    "6V52.19H235.23V86ZM235.23 67.33 231.64 64.91Q232.31 58.73 235.32 55.11Q238.33 51.49 243.96 51.49Q246"
    ".45 51.49 248.4 52.31Q250.35 53.13 251.93 54.92L246.22 61.53Q245.41 60.66 244.34 60.25Q243.26 59.84 "
    "241.84 59.84Q238.91 59.84 237.07 61.67Q235.23 63.5 235.23 67.33ZM275.2 86.7Q271.54 86.7 268.6 85.17Q"
    "265.66 83.64 263.9 80.99Q262.14 78.33 262 75.01V63Q262.14 59.68 263.93 57.07Q265.71 54.46 268.65 52."
    "98Q271.6 51.49 275.2 51.49Q279.89 51.49 283.6 53.82Q287.31 56.14 289.44 60.13Q291.58 64.11 291.58 69"
    ".15Q291.58 74.13 289.44 78.11Q287.31 82.08 283.6 84.39Q279.89 86.7 275.2 86.7ZM256.4 86V35.39H265.61"
    "V60.5L264.05 68.67L265.52 76.92V86ZM273.62 78.23Q276.14 78.23 278.07 77.07Q280 75.9 281.1 73.84Q282."
    "2 71.77 282.2 69.09Q282.2 66.42 281.1 64.35Q280 62.29 278.06 61.12Q276.13 59.96 273.61 59.96Q271.09 "
    "59.96 269.14 61.12Q267.19 62.29 266.12 64.34Q265.05 66.4 265.05 69.09Q265.05 71.79 266.13 73.85Q267."
    "2 75.92 269.15 77.08Q271.11 78.23 273.62 78.23ZM308.22 86.26 294.06 52.19H304.06L313.4 78.21H310.06L"
    "319.79 52.19H329.82L314.73 86.26ZM298.84 100.17 309.17 78.41 314.73 86.26 308.61 100.17ZM334.38 86V3"
    "5.39H343.59V86ZM351.71 86V52.19H360.92V86ZM356.31 46.76Q354.09 46.76 352.62 45.25Q351.15 43.74 351.1"
    "5 41.51Q351.15 39.29 352.62 37.78Q354.09 36.26 356.31 36.26Q358.61 36.26 360.04 37.78Q361.48 39.29 3"
    "61.48 41.51Q361.48 43.74 360.04 45.25Q358.61 46.76 356.31 46.76ZM380.71 86.79Q377.8 86.79 375.06 86."
    "03Q372.31 85.27 369.99 83.87Q367.67 82.48 365.99 80.54L371.47 75.01Q373.2 76.95 375.49 77.96Q377.79 "
    "78.97 380.59 78.97Q382.83 78.97 383.99 78.31Q385.15 77.65 385.15 76.41Q385.15 75.01 383.92 74.26Q382"
    ".69 73.5 380.74 72.95Q378.8 72.4 376.65 71.76Q374.5 71.12 372.54 70.02Q370.59 68.92 369.37 66.99Q368"
    ".14 65.05 368.14 61.99Q368.14 58.75 369.74 56.38Q371.33 54.01 374.25 52.69Q377.17 51.37 381.18 51.37"
    "Q385.36 51.37 388.77 52.83Q392.17 54.29 394.38 57.21L388.88 62.74Q387.34 60.89 385.4 60.04Q383.46 59"
    ".19 381.27 59.19Q379.2 59.19 378.13 59.81Q377.05 60.43 377.05 61.57Q377.05 62.81 378.28 63.51Q379.5 "
    "64.21 381.44 64.74Q383.39 65.26 385.53 65.94Q387.67 66.61 389.62 67.79Q391.56 68.97 392.78 70.93Q394"
    ".01 72.89 394.01 76.03Q394.01 80.98 390.42 83.88Q386.83 86.79 380.71 86.79Z"
)
DESKTOP_PATH = (
    "M173.41 127V124.69H177.46Q179.04 124.69 180.24 124.01Q181.44 123.33 182.11 122.1Q182.78 120.88 182.7"
    "8 119.28Q182.78 117.69 182.1 116.48Q181.42 115.27 180.22 114.59Q179.02 113.91 177.46 113.91H173.41V1"
    "11.6H177.52Q179.2 111.6 180.63 112.18Q182.06 112.77 183.12 113.81Q184.19 114.86 184.78 116.25Q185.38"
    " 117.65 185.38 119.3Q185.38 120.93 184.78 122.34Q184.19 123.74 183.13 124.79Q182.08 125.83 180.65 12"
    "6.42Q179.22 127 177.57 127ZM171.67 127V111.6H174.2V127ZM192.95 127V111.6H195.48V127ZM194.69 127V124."
    "69H203.31V127ZM194.69 120.25V118.02H202.57V120.25ZM194.69 113.91V111.6H203.2V113.91ZM215.22 127.22Q2"
    "13.4 127.22 212.12 126.56Q210.84 125.9 209.83 124.62L211.55 122.91Q212.19 123.83 213.07 124.35Q213.9"
    "5 124.87 215.31 124.87Q216.59 124.87 217.34 124.34Q218.1 123.81 218.1 122.89Q218.1 122.12 217.71 121"
    ".63Q217.31 121.15 216.66 120.83Q216.01 120.51 215.23 120.26Q214.45 120 213.67 119.69Q212.89 119.37 2"
    "12.24 118.88Q211.59 118.4 211.2 117.63Q210.8 116.86 210.8 115.67Q210.8 114.31 211.47 113.35Q212.14 1"
    "12.39 213.29 111.89Q214.43 111.38 215.84 111.38Q217.36 111.38 218.56 111.97Q219.75 112.57 220.5 113."
    "49L218.79 115.21Q218.13 114.46 217.41 114.1Q216.7 113.73 215.77 113.73Q214.63 113.73 213.98 114.2Q21"
    "3.33 114.66 213.33 115.49Q213.33 116.2 213.73 116.63Q214.12 117.06 214.77 117.35Q215.42 117.65 216.2"
    " 117.91Q216.98 118.18 217.76 118.51Q218.54 118.84 219.19 119.35Q219.84 119.87 220.24 120.69Q220.63 1"
    "21.5 220.63 122.73Q220.63 124.8 219.17 126.01Q217.71 127.22 215.22 127.22ZM237.47 127 230.34 118.97 "
    "237.32 111.6H240.55L232.85 119.61V118.22L240.77 127ZM228.16 127V111.6H230.69V127ZM251.82 127V112.04H"
    "254.35V127ZM246.8 113.91V111.6H259.37V113.91ZM273.65 127.22Q272 127.22 270.57 126.6Q269.14 125.99 26"
    "8.06 124.9Q266.98 123.81 266.38 122.37Q265.77 120.93 265.77 119.28Q265.77 117.63 266.38 116.2Q266.98"
    " 114.77 268.05 113.68Q269.12 112.59 270.54 111.98Q271.96 111.38 273.61 111.38Q275.26 111.38 276.68 1"
    "11.98Q278.09 112.59 279.17 113.68Q280.25 114.77 280.86 116.21Q281.46 117.65 281.46 119.3Q281.46 120."
    "95 280.86 122.39Q280.25 123.83 279.18 124.91Q278.12 125.99 276.7 126.6Q275.28 127.22 273.65 127.22ZM"
    "273.61 124.8Q275.17 124.8 276.35 124.1Q277.52 123.39 278.19 122.15Q278.86 120.91 278.86 119.28Q278.8"
    "6 118.07 278.48 117.07Q278.09 116.07 277.39 115.33Q276.69 114.59 275.73 114.2Q274.77 113.8 273.61 11"
    "3.8Q272.07 113.8 270.89 114.49Q269.71 115.19 269.04 116.42Q268.37 117.65 268.37 119.28Q268.37 120.49"
    " 268.75 121.51Q269.14 122.53 269.83 123.26Q270.53 123.99 271.49 124.39Q272.46 124.8 273.61 124.8ZM29"
    "0.77 121.19V118.99H294.62Q295.4 118.99 296.01 118.68Q296.62 118.36 296.98 117.78Q297.33 117.2 297.33"
    " 116.4Q297.33 115.59 296.98 115.01Q296.62 114.43 296.01 114.11Q295.4 113.8 294.62 113.8H290.77V111.6"
    "H294.75Q296.21 111.6 297.36 112.19Q298.52 112.79 299.19 113.86Q299.86 114.94 299.86 116.39Q299.86 11"
    "7.85 299.19 118.93Q298.52 120 297.36 120.6Q296.21 121.19 294.75 121.19ZM289.03 127V111.6H291.56V127Z"
)
WATERMARK_NAME = (
    "M57.56 23.22Q56.02 23.22 54.69 22.66Q53.36 22.1 52.37 21.11Q51.37 20.11 50.81 18.79Q50.25 17.47 50.2"
    "5 15.95Q50.25 14.42 50.81 13.11Q51.36 11.8 52.35 10.81Q53.34 9.82 54.66 9.27Q55.98 8.72 57.52 8.72Q5"
    "9.07 8.72 60.39 9.27Q61.71 9.82 62.7 10.81Q63.7 11.8 64.25 13.12Q64.81 14.45 64.81 15.97Q64.81 17.49"
    " 64.25 18.81Q63.7 20.13 62.71 21.12Q61.72 22.11 60.41 22.66Q59.09 23.22 57.56 23.22ZM57.52 20.69Q58."
    "87 20.69 59.88 20.09Q60.88 19.49 61.45 18.42Q62.02 17.36 62.02 15.95Q62.02 14.9 61.69 14.04Q61.37 13"
    ".19 60.77 12.55Q60.17 11.92 59.35 11.59Q58.53 11.25 57.52 11.25Q56.19 11.25 55.19 11.84Q54.18 12.43 "
    "53.61 13.49Q53.04 14.54 53.04 15.95Q53.04 17 53.37 17.88Q53.69 18.75 54.29 19.38Q54.88 20 55.71 20.3"
    "4Q56.53 20.69 57.52 20.69ZM66.69 23V13.34H69.32V23ZM69.32 17.66 68.29 16.98Q68.48 15.21 69.34 14.18Q"
    "70.2 13.14 71.81 13.14Q72.52 13.14 73.08 13.38Q73.64 13.61 74.09 14.12L72.46 16.01Q72.23 15.76 71.92"
    " 15.64Q71.61 15.52 71.21 15.52Q70.37 15.52 69.84 16.05Q69.32 16.57 69.32 17.66ZM80.74 23.2Q79.69 23."
    "2 78.85 22.76Q78.01 22.32 77.51 21.57Q77.01 20.81 76.97 19.86V16.43Q77.01 15.48 77.52 14.73Q78.03 13"
    ".99 78.87 13.57Q79.71 13.14 80.74 13.14Q82.08 13.14 83.14 13.8Q84.2 14.47 84.81 15.61Q85.42 16.75 85"
    ".42 18.18Q85.42 19.61 84.81 20.74Q84.2 21.88 83.14 22.54Q82.08 23.2 80.74 23.2ZM75.37 23V8.54H78V15."
    "71L77.55 18.05L77.97 20.41V23ZM80.29 20.78Q81.01 20.78 81.56 20.45Q82.11 20.11 82.42 19.52Q82.74 18."
    "93 82.74 18.17Q82.74 17.41 82.42 16.82Q82.11 16.23 81.56 15.89Q81 15.56 80.28 15.56Q79.56 15.56 79.0"
    "1 15.89Q78.45 16.23 78.14 16.81Q77.84 17.4 77.84 18.17Q77.84 18.94 78.15 19.53Q78.45 20.12 79.01 20."
    "45Q79.57 20.78 80.29 20.78ZM90.17 23.07 86.13 13.34H88.98L91.65 20.77H90.7L93.48 13.34H96.34L92.03 2"
    "3.07ZM87.49 27.05 90.44 20.83 92.03 23.07 90.28 27.05ZM97.65 23V8.54H100.28V23ZM102.6 23V13.34H105.2"
    "3V23ZM103.91 11.79Q103.28 11.79 102.86 11.36Q102.44 10.92 102.44 10.29Q102.44 9.65 102.86 9.22Q103.2"
    "8 8.79 103.91 8.79Q104.57 8.79 104.98 9.22Q105.39 9.65 105.39 10.29Q105.39 10.92 104.98 11.36Q104.57"
    " 11.79 103.91 11.79ZM110.88 23.23Q110.05 23.23 109.27 23.01Q108.48 22.79 107.82 22.39Q107.16 22 106."
    "68 21.44L108.24 19.86Q108.74 20.41 109.39 20.7Q110.05 20.99 110.85 20.99Q111.49 20.99 111.82 20.8Q11"
    "2.15 20.61 112.15 20.26Q112.15 19.86 111.8 19.64Q111.45 19.43 110.89 19.27Q110.34 19.11 109.72 18.93"
    "Q109.11 18.75 108.55 18.44Q107.99 18.12 107.64 17.57Q107.29 17.02 107.29 16.14Q107.29 15.21 107.75 1"
    "4.54Q108.2 13.86 109.04 13.48Q109.87 13.11 111.02 13.11Q112.21 13.11 113.19 13.52Q114.16 13.94 114.7"
    "9 14.78L113.22 16.36Q112.78 15.82 112.22 15.58Q111.67 15.34 111.04 15.34Q110.45 15.34 110.15 15.52Q1"
    "09.84 15.7 109.84 16.02Q109.84 16.38 110.19 16.57Q110.54 16.77 111.09 16.92Q111.65 17.07 112.26 17.2"
    "7Q112.87 17.46 113.43 17.8Q113.98 18.13 114.33 18.7Q114.68 19.25 114.68 20.15Q114.68 21.57 113.66 22"
    ".4Q112.63 23.23 110.88 23.23Z"
)
WATERMARK_DESKTOP = (
    "M122.74 23V21.74H124.95Q125.81 21.74 126.46 21.37Q127.12 21 127.48 20.33Q127.85 19.66 127.85 18.79Q1"
    "27.85 17.92 127.48 17.26Q127.11 16.6 126.45 16.23Q125.8 15.86 124.95 15.86H122.74V14.6H124.98Q125.89"
    " 14.6 126.67 14.92Q127.45 15.24 128.04 15.81Q128.62 16.38 128.94 17.14Q129.27 17.9 129.27 18.8Q129.2"
    "7 19.69 128.94 20.46Q128.62 21.22 128.04 21.79Q127.47 22.36 126.69 22.68Q125.91 23 125.01 23ZM121.79"
    " 23V14.6H123.17V23ZM133.07 23V14.6H134.45V23ZM134.02 23V21.74H138.72V23ZM134.02 19.32V18.1H138.31V19"
    ".32ZM134.02 15.86V14.6H138.66V15.86ZM144.89 23.12Q143.89 23.12 143.2 22.76Q142.5 22.4 141.95 21.7L14"
    "2.89 20.77Q143.23 21.27 143.71 21.55Q144.19 21.84 144.94 21.84Q145.63 21.84 146.05 21.55Q146.46 21.2"
    "6 146.46 20.76Q146.46 20.34 146.25 20.07Q146.03 19.81 145.68 19.63Q145.32 19.46 144.9 19.32Q144.47 1"
    "9.18 144.04 19.01Q143.62 18.84 143.26 18.57Q142.91 18.31 142.69 17.89Q142.48 17.47 142.48 16.82Q142."
    "48 16.08 142.84 15.55Q143.21 15.03 143.83 14.76Q144.46 14.48 145.23 14.48Q146.05 14.48 146.71 14.8Q1"
    "47.36 15.13 147.77 15.63L146.83 16.57Q146.47 16.16 146.08 15.96Q145.69 15.76 145.19 15.76Q144.57 15."
    "76 144.21 16.02Q143.86 16.27 143.86 16.72Q143.86 17.11 144.07 17.34Q144.29 17.58 144.64 17.74Q145 17"
    ".9 145.42 18.04Q145.85 18.19 146.28 18.37Q146.7 18.55 147.06 18.83Q147.41 19.11 147.63 19.56Q147.84 "
    "20 147.84 20.67Q147.84 21.8 147.04 22.46Q146.25 23.12 144.89 23.12ZM156.7 23 152.81 18.62 156.61 14."
    "6H158.38L154.18 18.97V18.21L158.5 23ZM151.62 23V14.6H153V23ZM164.2 23V14.84H165.58V23ZM161.46 15.86V"
    "14.6H168.31V15.86ZM175.78 23.12Q174.88 23.12 174.1 22.78Q173.32 22.45 172.73 21.85Q172.14 21.26 171."
    "81 20.47Q171.48 19.69 171.48 18.79Q171.48 17.89 171.81 17.11Q172.14 16.33 172.72 15.73Q173.31 15.14 "
    "174.08 14.81Q174.85 14.48 175.75 14.48Q176.65 14.48 177.43 14.81Q178.2 15.14 178.79 15.73Q179.38 16."
    "33 179.71 17.11Q180.04 17.9 180.04 18.8Q180.04 19.7 179.71 20.49Q179.38 21.27 178.8 21.86Q178.21 22."
    "45 177.44 22.78Q176.67 23.12 175.78 23.12ZM175.75 21.8Q176.61 21.8 177.25 21.42Q177.89 21.03 178.26 "
    "20.35Q178.62 19.68 178.62 18.79Q178.62 18.13 178.41 17.58Q178.2 17.04 177.82 16.63Q177.43 16.23 176."
    "91 16.02Q176.39 15.8 175.75 15.8Q174.91 15.8 174.27 16.18Q173.63 16.56 173.26 17.23Q172.9 17.9 172.9"
    " 18.79Q172.9 19.45 173.11 20.01Q173.32 20.56 173.7 20.96Q174.07 21.36 174.6 21.58Q175.13 21.8 175.75"
    " 21.8ZM184.79 19.83V18.63H186.89Q187.32 18.63 187.65 18.46Q187.98 18.29 188.17 17.97Q188.37 17.65 18"
    "8.37 17.22Q188.37 16.78 188.17 16.46Q187.98 16.14 187.65 15.97Q187.32 15.8 186.89 15.8H184.79V14.6H1"
    "86.96Q187.75 14.6 188.38 14.92Q189.01 15.25 189.38 15.83Q189.75 16.42 189.75 17.21Q189.75 18.01 189."
    "38 18.6Q189.01 19.18 188.38 19.51Q187.75 19.83 186.96 19.83ZM183.84 23V14.6H185.22V23Z"
)
LOCKUP_WIDTH = 414

GRAD = (-203.5, -117.5, 47.5, 82.3)           # gradient vector, arm-local frame
SEAM = "#090D16"


def pt(r, a):
    a = math.radians(a)
    return (r * math.cos(a), r * math.sin(a))


def f(q):
    return "%.1f,%.1f" % q


def curve(p):
    return [pt(R0 + (R1 - R0) * i / N, p + S * i / N) for i in range(N + 1)]


def arm_path():
    c0, c1 = curve(0), curve(120)[::-1]
    return ("M" + f(c0[0]) + " " + " ".join("L" + f(q) for q in c0[1:])
            + " A%d,%d 0 0 1 " % (R1, R1) + f(pt(R1, 120 + S)) + " "
            + " ".join("L" + f(q) for q in c1[1:])
            + " A%d,%d 0 0 0 " % (R0, R0) + f(pt(R0, 0)) + "Z")


def edge_path():
    c0 = curve(0)
    return "M" + f(c0[0]) + " " + " ".join("L" + f(q) for q in c0[1:])


RING = ("M-222,0 a222,222 0 1,0 444,0 a222,222 0 1,0 -444,0 Z "
        "M-112,0 a112,112 0 1,0 224,0 a112,112 0 1,0 -224,0 Z")


def defs_color(prefix=""):
    g = ""
    for k, (a, b, c) in enumerate(RAMPS):
        g += ('<linearGradient id="%sag%d" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s">'
              '<stop offset="0" stop-color="%s"/><stop offset="0.5" stop-color="%s"/>'
              '<stop offset="1" stop-color="%s"/></linearGradient>\n' % ((prefix, k) + GRAD + (a, b, c)))
    return (g
            + '<linearGradient id="%srm" gradientUnits="userSpaceOnUse" x1="0" y1="-220" x2="0" y2="220">'
              '<stop offset="0" stop-color="#fff" stop-opacity="0.45"/>'
              '<stop offset="1" stop-color="#fff" stop-opacity="0.05"/></linearGradient>\n' % prefix
            + '<clipPath id="%srg"><path clip-rule="evenodd" d="%s"/></clipPath>\n' % (prefix, RING)
            + '<path id="%sarm" d="%s"/>\n<path id="%sedg" fill="none" d="%s"/>\n'
            % (prefix, arm_path(), prefix, edge_path()))


def mark_color(prefix="", shadow=True):
    """Full-colour mark, centred on the origin, radius 220."""
    p = prefix
    rot = ["", ' transform="rotate(120)"', ' transform="rotate(240)"']
    s = ""
    if shadow:
        s += '<path transform="translate(0,12)" fill-rule="evenodd" fill="#000" opacity="0.3" d="%s"/>\n' % RING
    s += '<g clip-path="url(#%srg)">\n' % p
    for k in range(3):
        s += '<use href="#%sarm" fill="url(#%sag%d)"%s/>\n' % (p, p, k, rot[k])
    s += '<g stroke="%s" stroke-opacity="0.16" stroke-width="14" stroke-linecap="round">' % SEAM
    s += "".join('<use href="#%sedg"%s/>' % (p, r) for r in rot) + "</g>\n"
    s += '<g stroke="%s" stroke-opacity="0.85" stroke-width="4">' % SEAM
    s += "".join('<use href="#%sedg"%s/>' % (p, r) for r in rot) + "</g>\n</g>\n"
    s += '<circle r="219" fill="none" stroke="url(#%srm)" stroke-width="2"/>\n' % p
    return s


def svg(w, h, vb, body, extra=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'width="%s" height="%s" viewBox="%s"%s>\n%s</svg>\n' % (w, h, vb, extra, body))


def distributor_logo():
    body = "<defs>\n" + defs_color() + "</defs>\n"
    body += '<g transform="translate(64,64) scale(0.2734)">\n' + mark_color() + "</g>\n"
    return svg(128, 128, "0 0 128 128", body)


def symbolic_arm(p0, p1, k, off=8.0, prec=2):
    """Arm between spiral phases p0..p1, baked to 16x16 pixel coordinates (single path data)."""
    def q(r, a):
        x, y = pt(r, a + 120 * k)
        return "%.*f,%.*f" % (prec, x * k16 + off, prec, y * k16 + off)
    k16 = 16.0 / 512 * 1.16
    c0 = [(R0 + (R1 - R0) * i / N, p0 + S * i / N) for i in range(N + 1)]
    c1 = [(R0 + (R1 - R0) * i / N, p1 + S * i / N) for i in range(N + 1)][::-1]
    d = "M" + q(*c0[0]) + "".join("L" + q(*c) for c in c0[1:])
    d += "A%.*f,%.*f 0 0 1 " % (prec, R1 * k16, prec, R1 * k16) + q(*c1[0])
    d += "".join("L" + q(*c) for c in c1[1:])
    d += "A%.*f,%.*f 0 0 0 " % (prec, R0 * k16, prec, R0 * k16) + q(*c0[0]) + "Z"
    return d


def distributor_logo_symbolic():
    # 16x16, one flat path, arms separated by ~1.5px transparent gaps (phase inset on both seams).
    inset = 7.0
    d = "".join(symbolic_arm(inset, 120 - inset, k) for k in range(3))
    return svg(16, 16, "0 0 16 16", '<path fill="#bebebe" d="%s"/>\n' % d)


def wordmark(dark=True):
    """The lockup: the mark on the left, "Orbylis" top right and "DESKTOP" under it."""
    fg, sub = ("#F5F5F7", "#9AA0AA") if dark else ("#1E293B", "#64748B")
    body = "<defs>\n" + defs_color() + "</defs>\n"
    if dark:
        body += '<rect width="%d" height="160" fill="#1c1d21"/>\n' % LOCKUP_WIDTH
    body += '<g transform="translate(80,80) scale(0.2727)">\n' + mark_color() + "</g>\n"
    body += '<path fill="%s" d="%s"/>\n<path fill="%s" d="%s"/>\n' % (fg, NAME_PATH, sub, DESKTOP_PATH)
    return svg(LOCKUP_WIDTH * 4, 640, "0 0 %d 160" % LOCKUP_WIDTH, body)


def wallpaper():
    """3840x2160 dark slate/indigo gradient with a low-contrast iris motif."""
    arms = "".join('<use href="#arm" transform="rotate(%d)"/>' % a for a in (0, 120, 240))
    edges = "".join('<use href="#edg" transform="rotate(%d)"/>' % a for a in (0, 120, 240))
    body = ('<defs>\n'
            '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#0F172A"/><stop offset="0.55" stop-color="#1E1B4B"/>'
            '<stop offset="1" stop-color="#312E81"/></linearGradient>\n'
            '<radialGradient id="glow" cx="0.72" cy="0.45" r="0.55">'
            '<stop offset="0" stop-color="#4F46E5" stop-opacity="0.35"/>'
            '<stop offset="1" stop-color="#4F46E5" stop-opacity="0"/></radialGradient>\n'
            '<clipPath id="rg"><path clip-rule="evenodd" d="%s"/></clipPath>\n'
            '<path id="arm" d="%s"/>\n<path id="edg" fill="none" d="%s"/>\n</defs>\n'
            '<rect width="3840" height="2160" fill="url(#bg)"/>\n'
            '<rect width="3840" height="2160" fill="url(#glow)"/>\n'
            '<g transform="translate(2760,1000) scale(4.6)" clip-path="url(#rg)">\n'
            '<g fill="#8B5CF6" fill-opacity="0.05">%s</g>\n'
            '<g stroke="#A5B4FC" stroke-opacity="0.09" stroke-width="2.5" fill="none">%s</g>\n</g>\n'
            ) % (RING, arm_path(), edge_path(), arms, edges)
    return svg(3840, 2160, "0 0 3840 2160", body)


def plymouth_logo():
    body = "<defs>\n" + defs_color() + "</defs>\n"
    body += '<g transform="translate(128,128) scale(0.42)">\n' + mark_color(shadow=False) + "</g>\n"
    return svg(256, 256, "0 0 256 256", body)


def plymouth_throbber(i, n):
    """One throbber frame: static mark plus a rotating indigo/violet arc ring."""
    ang = 360.0 * i / n
    r = 118
    a0, a1 = pt(r, ang), pt(r, ang + 100)
    body = "<defs>\n" + defs_color() + (
        '<linearGradient id="ring" gradientUnits="userSpaceOnUse" x1="-120" y1="-120" x2="120" y2="120">'
        '<stop offset="0" stop-color="#4F46E5"/><stop offset="1" stop-color="#8B5CF6"/></linearGradient>\n'
        "</defs>\n")
    body += '<g transform="translate(144,144)">\n'
    body += '<circle r="%d" fill="none" stroke="#4F46E5" stroke-opacity="0.18" stroke-width="5"/>\n' % r
    body += ('<path d="M%s A%d,%d 0 0 1 %s" fill="none" stroke="url(#ring)" stroke-width="5" '
             'stroke-linecap="round"/>\n' % (f(a0), r, r, f(a1)))
    body += '<g transform="scale(0.36)">\n' + mark_color(shadow=False) + "</g>\n</g>\n"
    return svg(288, 288, "0 0 288 288", body)


def plymouth_watermark():
    """The name under the maker's logo and the spinner (the mark itself is in the spinner)."""
    body = '<path fill="#D6D8DD" d="%s"/>\n<path fill="#8A8F99" d="%s"/>\n' % (WATERMARK_NAME, WATERMARK_DESKTOP)
    return svg(240, 32, "0 0 240 32", body)


def plymouth_prompt():
    """Small password-prompt assets for the two-step plugin (LUKS / disk unlock)."""
    return {
        "bullet.svg": svg(14, 14, "0 0 14 14", '<circle cx="7" cy="7" r="5" fill="#F5F5F7"/>\n'),
        "entry.svg": svg(300, 36, "0 0 300 36",
                         '<rect x="1" y="1" width="298" height="34" rx="6" fill="#000000" '
                         'stroke="#4F46E5" stroke-width="2"/>\n'),
        "box.svg": svg(360, 56, "0 0 360 56",
                       '<rect x="1" y="1" width="358" height="54" rx="10" fill="#000000" '
                       'fill-opacity="0.85" stroke="#312E81" stroke-width="2"/>\n'),
        "lock.svg": svg(32, 32, "0 0 32 32",
                        '<path d="M9,14 V10 a7,7 0 0 1 14,0 V14" fill="none" stroke="#F5F5F7" '
                        'stroke-width="3"/>\n<rect x="5" y="14" width="22" height="15" rx="3" fill="#F5F5F7"/>\n'),
    }


def fastfetch_logo(w=24, h=12):
    """The mark as braille text for fastfetch: $1..$3 select the colour of each arm (see fastfetch.jsonc)."""
    bits = ((1, 8), (2, 16), (4, 32), (64, 128))

    def arm(x, y):
        r = math.hypot(x, y)
        if not R0 <= r <= R1:
            return None
        a = (math.degrees(math.atan2(y, x)) - S * (r - R0) / (R1 - R0)) % 360
        if math.radians(min(a % 120, 120 - a % 120)) * r < 9:  # the seam between two arms
            return None
        return int(a // 120)

    lines = []
    for j in range(h):
        line, colour = "", None
        for i in range(w):
            dots, arms = 0, []
            for sy in range(4):
                for sx in range(2):
                    k = arm(((i + (sx + 0.5) / 2) / w * 2 - 1) * 224, ((j + (sy + 0.5) / 4) / h * 2 - 1) * 224)
                    if k is not None:
                        dots |= bits[sy][sx]
                        arms.append(k)
            if dots:
                k = max(range(3), key=arms.count)
                if k != colour:
                    line, colour = line + "$%d" % (k + 1), k
                line += chr(0x2800 + dots)
            else:
                line += " "
        lines.append(line.rstrip())
    return "\n".join(lines) + "\n"


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    files = {
        "distributor-logo.svg": distributor_logo(),
        "distributor-logo-symbolic.svg": distributor_logo_symbolic(),
        "orbylis-wordmark.svg": wordmark(True),
        "orbylis-wordmark-light.svg": wordmark(False),
        "orbylis-wallpaper.svg": wallpaper(),
        "plymouth-logo.svg": plymouth_logo(),
        "fastfetch-logo.txt": fastfetch_logo(),
    }
    for name, data in files.items():
        (out / name).write_text(data, encoding="utf-8")
    ply = out / "plymouth"
    ply.mkdir(exist_ok=True)
    for name, data in plymouth_prompt().items():
        (ply / name).write_text(data)
    (ply / "watermark.svg").write_text(plymouth_watermark())
    thr = out / "throbber"
    thr.mkdir(exist_ok=True)
    frames = 36
    for i in range(frames):
        (thr / ("throbber-%04d.svg" % (i + 1))).write_text(plymouth_throbber(i, frames))


if __name__ == "__main__":
    main()
