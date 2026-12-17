import QtQuick
import QtQuick.Controls as Controls
import org.kde.kirigami as Kirigami

// Shared rating/score star.
//
// On Windows the bundled runtime does not reliably recolor Breeze symbolic
// icons through Kirigami.Icon.color, so "starred-symbolic" falls back to the
// black fill baked into the SVG and becomes nearly invisible on dark themes.
// Render a real star glyph there instead; Linux keeps using Kirigami.Icon so
// its existing KIconThemes tinting behaviour is unchanged.
Item {
    id: root

    property bool filled:      true
    // When true, an unfilled star is drawn as an outline (score dialogs).
    // When false, an unfilled star keeps the solid shape in a muted colour
    // (rating indicators on cards), matching the previous icon behaviour.
    property bool outline:     false
    property real starSize:    16

    readonly property bool _windows: Qt.platform.os === "windows"

    readonly property color _filledColor: _windows
                                          ? "#f5c542"
                                          : Kirigami.Theme.highlightColor

    // On Windows pick a muted version of the theme's foreground colour so the
    // star stays visible on both dark and light themes instead of relying on
    // disabledTextColor's palette group. Linux keeps the existing colours.
    readonly property color _windowsEmptyColor: Qt.rgba(
        Kirigami.Theme.textColor.r,
        Kirigami.Theme.textColor.g,
        Kirigami.Theme.textColor.b,
        0.55)

    readonly property color _emptyColor: _windows
                                         ? _windowsEmptyColor
                                         : (outline
                                            ? Kirigami.Theme.highlightColor
                                            : Kirigami.Theme.disabledTextColor)

    implicitWidth:  starSize
    implicitHeight: starSize

    Kirigami.Icon {
        anchors.fill: parent
        visible: !root._windows
        source: !root.filled && root.outline
                ? "non-starred-symbolic"
                : "starred-symbolic"
        color: root.filled ? root._filledColor : root._emptyColor
    }

    Controls.Label {
        anchors.fill: parent
        visible: root._windows
        text: !root.filled && root.outline ? "☆" : "★"
        color: root.filled ? root._filledColor : root._emptyColor
        font.pixelSize: Math.max(1, Math.round(root.starSize * 0.9))
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
}
