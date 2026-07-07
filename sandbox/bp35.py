from typing import List, Tuple

import arc_agi
import matplotlib.pyplot as plt
import numpy as np
from arcengine import GameAction
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button


def get_diffs(arrs: List[List[np.ndarray]]) -> List[Tuple[int, np.ndarray]]:
    diff_arrays = []
    index = []
    counter = -1
    for i, array_list in enumerate(arrs):
        for array in array_list:
            counter += 1
            if counter == 0:  # diff_arrays empty
                last_array = array
                continue
            index += [i]
            diff_arrays.append(array - last_array)
            last_array = array.copy()
    return list(zip(index, diff_arrays))


def generate_images(
    indexed_arrs: List[Tuple[int, np.ndarray]],
) -> List[Tuple[Tuple[int, int], np.ndarray]]:
    all_vals = set()
    # breakpoint()
    for _, a in indexed_arrs:
        all_vals.update(set(a.ravel()))
    min_val = min(all_vals)
    max_val = max(all_vals)

    ndiffs, index = [], []
    for enumeration, (i, diff_values) in enumerate(indexed_arrs):
        index.append((i, enumeration))
        if max_val - min_val == 0:
            # Handle the case where all difference values are identical
            normalized_diffs = np.zeros_like(diff_values, dtype=np.uint8)
        else:
            # Linear rescaling to [0, 255]
            normalized_diffs = (
                255.0 * (diff_values - min_val) / (max_val - min_val)
            ).astype(np.uint8)

        # 3. Reshape the 1D array back into a 64x64 grid
        # imageGrid = normalized_diffs.reshape(64, 64)
        ndiffs.append(normalized_diffs)
    return list(zip(index, ndiffs))


def save_diffs(a):
    pass


def show_movie(image_list):

    # Configuration
    interval_ms = 500  # 0.5 seconds per frame
    current_frame = 0
    is_playing = True
    # Set up the figure and axis
    fig, ax = plt.subplots(figsize=(6, 6))
    plt.subplots_adjust(bottom=0.2)  # Make room for playback buttons at the bottom

    # Initial plot setup
    idx, first_img = image_list[0]
    im_display = ax.imshow(first_img, cmap="gray", vmin=0, vmax=255)
    title_text = ax.set_title(f"Index i = {idx}", fontsize=14)
    ax.axis("off")  # Hide axis ticks

    def update(frame_idx):
        """Updates the image and the title for the current frame."""
        nonlocal current_frame
        current_frame = frame_idx

        # Get index and image from your tuple list
        idx, img = image_list[current_frame]

        # Update data sources without rebuilding the plot
        im_display.set_data(img)
        title_text.set_text(f"Index i = {idx}")
        fig.canvas.draw_idle()
        return im_display, title_text

    def next_frame(event=None):
        """Advances to the next frame (loops back to 0 at the end)."""
        nonlocal current_frame
        nxt = (current_frame + 1) % len(image_list)
        update(nxt)

    def prev_frame(event=None):
        """Steps backward to the previous frame."""
        nonlocal current_frame
        prev = (current_frame - 1) % len(image_list)
        update(prev)

    def toggle_play(event):
        """Toggles the animation state between play and pause."""
        nonlocal is_playing
        if is_playing:
            ani.pause()
            btn_play.label.set_text("▶ Play")
        else:
            ani.resume()
            btn_play.label.set_text("❚❚ Pause")
        is_playing = not is_playing
        fig.canvas.draw_idle()

    # Create the core animation loop
    ani = FuncAnimation(
        fig,
        update,
        frames=len(image_list),
        interval=interval_ms,
        blit=False,
        repeat=False,
    )

    # --- Add UI Buttons ---
    # Define button positions [left, bottom, width, height]
    ax_prev = plt.axes([0.25, 0.05, 0.15, 0.065])
    ax_play = plt.axes([0.425, 0.05, 0.15, 0.065])
    ax_next = plt.axes([0.60, 0.05, 0.15, 0.065])

    btn_prev = Button(ax_prev, "◀ Prev")
    btn_play = Button(ax_play, "❚❚ Pause")
    btn_next = Button(ax_next, "Next ▶")

    # Link buttons to their respective functions
    btn_play.on_clicked(toggle_play)
    btn_next.on_clicked(
        lambda e: [
            ani.pause(),
            btn_play.label.set_text("▶ Play"),
            globals().update(is_playing=False),
            next_frame(),
        ]
    )
    btn_prev.on_clicked(
        lambda e: [
            ani.pause(),
            btn_play.label.set_text("▶ Play"),
            globals().update(is_playing=False),
            prev_frame(),
        ]
    )

    plt.show()


if __name__ == "__main__":
    arc = arc_agi.Arcade(operation_mode=arc_agi.OperationMode.ONLINE)
    # TODO: find a way to disable image display
    env = arc.make("bp35", render_mode="terminal-fast")
    # breakpoint()
    observations = []
    # Take action4 5 times and observe
    for _ in range(5):
        observations.append(env.step(GameAction.ACTION4))
    diffs = get_diffs([o.frame for o in observations])

    save_diffs(diffs)

    imgs = generate_images(diffs)
    show_movie(imgs)
