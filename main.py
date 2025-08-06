import cv2
import math
from cvzone.HandTrackingModule import HandDetector

# Kamera ayarları
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# El algılama
detector = HandDetector(detectionCon=0.8)

# Tuş düzeni
keys = [
    ["Q","W","E","R","T","Y","U","I","O","P"],
    ["A","S","D","F","G","H","J","K","L",";"],
    ["Z","X","C","V","B","N","M",".",",","/"]
]

# Yazılan metni biriktirecek değişken
finalText = ""

# Tuşları çizecek fonksiyon
def drawAll(img, buttonList):
    for button in buttonList:
        x, y = button.pos
        w, h = button.size
        cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 255), cv2.FILLED)
        cv2.putText(img, button.text, (x + 25, y + 65),
                    cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)
    return img

# Buton sınıfı
class Button():
    def __init__(self, pos, text, size=[85, 85]):
        self.pos = pos
        self.size = size
        self.text = text

# Butonları oluştur
buttonList = []
for i, row in enumerate(keys):
    for j, key in enumerate(row):
        pos = [100 * j + 50, 100 * i + 50]
        buttonList.append(Button(pos, key))

# Tıklama (pinch) eşik değeri
PINCH_THRESHOLD = 100

# Debounce durum değişkeni
pinchActive = False

while True:
    success, img = cap.read()
    hands, img = detector.findHands(img)
    img = drawAll(img, buttonList)

    if hands:
        lmList = hands[0]['lmList']  # Landmark listesi
        # Her tuş için kontrol
        for button in buttonList:
            x, y = button.pos
            w, h = button.size

            # Tuş üzerinde hover
            if x < lmList[8][0] < x + w and y < lmList[8][1] < y + h:
                # Hover rengi
                cv2.rectangle(img, (x, y), (x + w, y + h), (175, 0, 175), cv2.FILLED)
                cv2.putText(img, button.text, (x + 20, y + 65),
                            cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)

                # İki parmak arasındaki mesafe
                l = math.hypot(
                    lmList[8][0] - lmList[12][0],
                    lmList[8][1] - lmList[12][1]
                )

                # Eşik altındaysa ve daha önce pinch aktif değilse tıkla
                if l < PINCH_THRESHOLD and not pinchActive:
                    pinchActive = True
                    finalText += button.text
                    # Tıklama rengi
                    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), cv2.FILLED)
                    cv2.putText(img, button.text, (x + 20, y + 65),
                                cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)

                # Parmaklar tekrar açıldığında debounce sıfırlansın
                elif l >= PINCH_THRESHOLD and pinchActive:
                    pinchActive = False

    # Yazıyı ekranda göster
    cv2.rectangle(img, (50, 350), (700, 450), (175, 0, 175), cv2.FILLED)
    cv2.putText(img, finalText, (60, 425),
                cv2.FONT_HERSHEY_PLAIN, 5, (255, 255, 255), 5)

    cv2.imshow("image", img)
    cv2.waitKey(1)
