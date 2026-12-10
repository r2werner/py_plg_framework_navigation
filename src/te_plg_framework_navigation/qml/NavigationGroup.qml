import QtQuick
import QtQuick.Layouts
import te_framework_qml.componentLib as Framework

/*!
    \qmltype NavigationGroup
    \inqmlmodule te_plg_framework_navigation_internal
    \brief Internal layout component that renders one node of the navigation tree.
    \internal

    The component creates a tab bar and page stack for a resolved navigation
    node. Horizontal nodes place the tab bar above the pages; vertical nodes
    place it beside them. Nested nodes use the same component recursively.

    Each item in \c group.items is either a page with \c id, \c title, and
    \c source fields, or another group with \c id, \c title, \c orientation,
    and \c items fields. The navigation plugin constructs this resolved data
    from the public Python configuration API. Application code should
    configure navigation through that API and the wrapper returned by
    \c navigation_wrapper_path(), rather than instantiate this implementation
    component directly.

    Pages are loaded on first visit and kept instantiated for the remainder of
    the application session.
*/
GridLayout {
    id: root

    /*!
        \qmlproperty var NavigationGroup::group

        Resolved navigation node containing its orientation and child items.
        Set by the navigation wrapper for the root node and by the component
        itself for nested groups.
    */
    required property var group
    columns: group.orientation === "vertical" ? 2 : 1
    rows: group.orientation === "vertical" ? 1 : 2
    rowSpacing: 0
    columnSpacing: 0

    Loader {
        id: bar
        Layout.fillWidth: root.group.orientation !== "vertical"
        Layout.fillHeight: root.group.orientation === "vertical"
        sourceComponent: root.group.orientation === "vertical" ? verticalBar : horizontalBar
    }

    Component {
        id: horizontalBar
        Framework.TabBar {
            objectName: "navigationBar_" + root.group.id
            Repeater {
                model: root.group.items
                Framework.TabButton {
                    required property var modelData
                    text: modelData.title
                }
            }
        }
    }

    Component {
        id: verticalBar
        Framework.TabBarVertical {
            objectName: "navigationBar_" + root.group.id
            Repeater {
                model: root.group.items
                Framework.TabButtonVertical {
                    required property var modelData
                    text: modelData.title
                }
            }
        }
    }

    StackLayout {
        id: stack
        Layout.fillWidth: true
        Layout.fillHeight: true
        currentIndex: bar.item ? bar.item.currentIndex : 0

        Repeater {
            model: root.group.items
            Loader {
                id: page
                required property var modelData
                property bool visited: false
                objectName: "navigationPage_" + modelData.id
                active: StackLayout.isCurrentItem || visited
                sourceComponent: modelData.items ? nestedGroup : pageContent
                onLoaded: visited = true

                Component {
                    id: pageContent
                    Loader {
                        source: page.modelData.source
                    }
                }

                Component {
                    id: nestedGroup
                    Loader {
                        Component.onCompleted: setSource("NavigationGroup.qml", {"group": page.modelData})
                    }
                }
            }
        }
    }
}
