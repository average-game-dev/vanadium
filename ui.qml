import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Effects
import Qt5Compat.GraphicalEffects

ApplicationWindow {
    width: 600
    height: 718
    visible: true

    Component.onCompleted: console.log("backend =", backend)

    ColumnLayout {
    anchors.fill: parent
    spacing: 0

    // =========================
    // COVER ART AREA (83.57%)
    // =========================
Item {

    DropArea {
        id: dropArea
        anchors.fill: parent

        onEntered: {
            console.log("drag entered cover area")
        }

        onDropped: function(drop) {
            if (drop.urls.length > 0) {
                console.log("dropped:", drop.urls[0])
                backend.dragIn(drop.urls[0])
            }
            drop.acceptProposedAction()
        }
    }

    Layout.fillWidth: true
    Layout.preferredHeight: parent.height * 0.8357
    clip: true

    // =========================
    // BACKGROUND (UNBLURRED)
    // =========================
    Image {
        id: coverBackground
        anchors.fill: parent
        source: backend.coverArt
        fillMode: Image.PreserveAspectCrop
    }

    // =========================
    // BLUR LAYER (SEPARATE, ABOVE BG)
    // =========================
    ShaderEffectSource {
        id: blurSource
        anchors.fill: parent
        sourceItem: coverBackground
        live: true
        hideSource: false
    }

    FastBlur {
        anchors.fill: parent
        source: blurSource
        radius: 100
    }

    Rectangle {
        anchors.fill: parent
        color: "white"
        opacity: 0.55
    }

    // =========================
    // CARD (SHADOW FIXED)
    // =========================
    Item {
        width: 256
        height: 256

        anchors.left: parent.left
        anchors.bottom: parent.bottom
        anchors.leftMargin: 32
        anchors.bottomMargin: 32

        // IMPORTANT: shadow must wrap the visible card, not the blur stack
        Rectangle {
            id: cardShadow
            anchors.fill: parent
            radius: 8
            color: "black"

            layer.enabled: true
            layer.effect: MultiEffect {
                shadowEnabled: true
                shadowColor: "#80000000"
                shadowBlur: 1.0
                shadowVerticalOffset: 10
            }
        }

        Rectangle {
            id: card
            anchors.fill: parent
            radius: 8
            clip: true
            color: Theme.coverArtColor

            Image {
                anchors.fill: parent
                source: backend.coverArt
                fillMode: Image.PreserveAspectCrop
            }
        }
    }
}

    // =========================
    // CONTROL PANEL (16.43%)
    // =========================
    Item {
        Layout.fillWidth: true
        Layout.preferredHeight: parent.height * 0.1643

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 15
            spacing: 10

            RowLayout {
                Layout.fillWidth: true

                Label { text: backend.FtrackTime }

                Slider {
                    Layout.fillWidth: true
                    from: 0
                    to: backend.trackDuration
                    value: backend.trackTime
                }

                Label { text: backend.FtrackDuration }
            }

            RowLayout {
                Layout.fillWidth: true

                ColumnLayout {
                    Layout.fillWidth: true

                    Label { text: backend.trackTitle }
                    Label { text: backend.trackArtists; opacity: 0.7 }
                }

                Item { Layout.fillWidth: true }

                RowLayout {
                    IconButton { iconSource: backend.previousButtonIcon; onClicked: backend.previous() }
                    IconButton { iconSource: backend.playPauseButtonIcon; onClicked: backend.playToggle() }
                    IconButton { iconSource: backend.nextButtonIcon; onClicked: backend.next() }
                    IconButton { iconSource: backend.audioSettingsButtonIcon; onClicked: backend.audioSettingsOpen() }
                    IconButton { iconSource: backend.volumeButtonIcon; onClicked: volumePopup.open() }
                }
            }
        }
    }
}

    // =========================
    // VOLUME POPUP
    // =========================
    Popup {
        id: volumePopup

        width: 60
        height: 250

        x: parent ? parent.width - width - 20 : 0
        y: parent ? parent.height - height - 80 : 0

        modal: false
        focus: true

        background: Rectangle {
            color: Theme.overlayBg
            radius: 10
        }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 1

            Image {
                Layout.alignment: Qt.AlignHCenter
                width: 25
                height: 25

                source: backend.volumeButtonIcon
                fillMode: Image.PreserveAspectFit
                smooth: true
            }

            Slider {
                Layout.alignment: Qt.AlignHCenter
                id: volSlider
                Layout.fillWidth: true
                from: -1
                to: 101
                Layout.preferredHeight: 160

                orientation: Qt.Vertical
                
                property bool userDragging: false

                value: userDragging ? value : backend.volume

                onPressedChanged: userDragging = pressed

                onValueChanged: {
                    if (userDragging) {
                        backend.volume = value
                    }
                }
            }

            Label {
                text: Math.round(backend.UIvolume) + "%"
                Layout.preferredWidth: 40
                horizontalAlignment: Text.AlignCenter
            }
        }
    }
}