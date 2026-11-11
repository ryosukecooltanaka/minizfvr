from dataclasses import dataclass
from pathlib import Path
from PyQt5.QtCore import QObject, pyqtSignal
from ..parameters import BaseParams

"""
Class to store parameters for the tail minizftt
Use python dataclass to simplify boiler plates
But basically it's just a bunch of attribtues
"""

@dataclass
class FreeSwimmingParams(BaseParams):

    # default config path (home directory)
    config_path: str = str(Path.home() / 'minizffs_config.json')
    log_path: str = str(Path.home())

    # camera settings
    camera_type: str = None
    dummy_video_path: str = './arena.avi'

    # multi-fish tracking!
    n_fish_to_track: int = 1

    # Calibration parameter
    # Minizffs itself will not have any explicit mechanism to do the calibration
    # So this needs to be specified in the config file. The GUI will show the pixel
    # size of the ROI, so what you should do is to adjust the ROI to an object with
    # known dimensions, and calcualte this
    mm_per_px: float = 0.1 

    # size threshold of fish detection to reject objects too big or small
    max_area_mm2: float = 5.0
    min_area_mm2: float = 1.0

    # image preprocessing parameters
    show_raw: bool = True
    show_bg: bool = False
    image_scale: float = 1.0
    dilate_size: int = 3
    color_invert: bool = True
    body_threshold: int = 0

    # tracking algo parameters
    roi_x: float = 10.0  # in the post-rescaling coordinate
    roi_y: float = 10.0
    roi_w: float = 100.0
    roi_h: float = 100.0

    # background update
    bg_alpha: float = 0.1
    bg_update_min_velocity: float = 5.0
    bg_update_max_velocity: float = 30.0 # unlikely that fish is this fast

    # Size of the memory to reserve (in #datapoints)
    # Note that this number will be distributed to multiple fish
    # and we are saving every 1 second
    trace_length: int = 10000

    # frame buffer size for passing around raw camera frame between parallel processes
    # defaulted to 1MB but overwrite from a config file when using better cameras with >1M px
    frame_buffer_byte_size: int = 1000000

    # save related
    save_duration: float = 60.0 # in seconds

    # communication: make sure they are the same across tracker and stim
    localhost_port: int = 6000

class FSParamObject(QObject, FreeSwimmingParams):
    """
    We combine the parameter class with QObject, so it can emit an event.
    This helps us keep the GUI and parameter behind it in sync without messing things up.

    Whenever we edit things from the GUI panel, callback functions will update the parameter.
    Then we will make the FSParamObject emit the paramChanged signal.
    This signal is then connected to a method that updates the GUI panel.

    This is better than calling the GUI update method directly from the GUI callback in terms of modularity
    (that is, direct calls can become too tangled as the app gets bigger)
    """
    # When the parameter object is changed in the GUI callback function, we emit this paramChagned signal.
    # This signal will be connected to the GUI refresh function of the control panel, to which the parameter object
    # itself will be handed as an argument. In addition, we also might need to update the scale of the ROI
    # if the scale of the frame presented changed (i.e., by changing rescaling factor or toggling between showing
    # raw and processed frames). This rescaling factor pertains to the history of the parameter and as such cannot
    # be computed solely based on the current parameter. As such, whenever we emit the paramChanged signal, we will
    # also compute the rescaling factor by comparing new & old parameters, and convey that factor to the Camera
    # panel through the float argument of the signal.
    paramChanged = pyqtSignal(float)




