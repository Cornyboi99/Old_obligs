#from oblig4.components.graphs import *


def _handle_plotly_click(state, event_data):
    """
    Processes the click event on the map and updates the dropdown with the selected municipality.

    Parameters:
    - state (dict): The current state of the application.
    - event_data (dict): The data from the plotly-click event.

    Updates:
    - state["selected_municipality"]: The name of the clicked municipality.
    """
    # Extract the clicked municipality from the hovertext
    if event_data and "points" in event_data:
        clicked_point = event_data["points"][0]
        clicked_municipality = clicked_point.get("hovertext")  # Extract hovertext (municipality name)

        if clicked_municipality:
            # Update the dropdown value in the state
            state["selected_municipality"] = clicked_municipality
            print(f"Selected Municipality: {clicked_municipality}")

            # Optionally update other components (e.g., graph)
            #update_graph(state)


def handle_tab_click(state, selected_tab):
    """
    Updates the selected tab in the application state.

    Parameters:
    - state (dict): The application's state dictionary.
    - selected_tab (str): The name of the tab that was clicked.

    Updates:
    - state["selected_tab"]: Sets the currently active tab.
    """
    try:
        # Update the selected tab in the state
        state["selected_tab"] = selected_tab
        print(f"Tab changed to: {selected_tab}")
    except Exception as e:
        print(f"Error updating selected tab: {e}")

