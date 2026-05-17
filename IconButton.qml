import QtQuick
import QtQuick.Layouts
import QtQuick.Controls

Button {
    id: root

    property string iconSource: ""
    property int size: 30

    Layout.preferredWidth: 32
    Layout.preferredHeight: 32
    Layout.minimumWidth: 32
    Layout.minimumHeight: 32
    Layout.maximumWidth: 32
    Layout.maximumHeight: 32

    background: Rectangle {
        anchors.fill: parent   // 👈 critical fix

        radius: 6
        color: root.hovered ? Theme.accent : "transparent"

        Behavior on color {
            ColorAnimation { duration: 120 }
        }
    }

    contentItem: Image {
        anchors.centerIn: parent

        width: 30
        height: 30

        source: root.iconSource
        fillMode: Image.PreserveAspectFit
        smooth: true
    }
}