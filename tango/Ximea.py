############################################################################
# This file is part of LImA, a Library for Image Acquisition
#
# Copyright (C) : 2009-2020
# European Synchrotron Radiation Facility
# CS40220 38043 Grenoble Cedex 9
# FRANCE
#
# Contact: lima@esrf.fr
#
# This is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This software is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, see <http://www.gnu.org/licenses/>.
############################################################################

# ----------------------------------------------------------------------------
# The Ximea camera plugin TANGO interface
# ----------------------------------------------------------------------------

from tango import AttrWriteType, DevState, DevBoolean, DevDouble, DevLong, DevString
from tango.server import Device, attribute, command, device_property

from lima import core
from lima import ximea as Xi
from lima.server import AttrHelper


# this is needed by get_control, so needs to be outside class Ximea
_Mode = {
    "12_STD_L": Xi.Camera.Mode_12_STD_L,
    "12_STD_H": Xi.Camera.Mode_12_STD_H,
    "14_STD_L": Xi.Camera.Mode_14_STD_L,
    "NONE": Xi.Camera.Mode_None,
    "14_STD_H": Xi.Camera.Mode_14_STD_H,
    "2_12_CMS_S_L": Xi.Camera.Mode_2_12_CMS_S_L,
    "2_12_CMS_S_H": Xi.Camera.Mode_2_12_CMS_S_H,
    "2_14_CMS_S_L": Xi.Camera.Mode_2_14_CMS_S_L,
    "2_14_CMS_S_H": Xi.Camera.Mode_2_14_CMS_S_H,
    "4_12_CMS_S_L": Xi.Camera.Mode_4_12_CMS_S_L,
    "4_12_CMS_S_H": Xi.Camera.Mode_4_12_CMS_S_H,
    "4_14_CMS_S_L": Xi.Camera.Mode_4_14_CMS_S_L,
    "4_14_CMS_S_H": Xi.Camera.Mode_4_14_CMS_S_H,
    "2_12_HDR_HL": Xi.Camera.Mode_2_12_HDR_HL,
    "2_12_HDR_L": Xi.Camera.Mode_2_12_HDR_L,
    "2_12_HDR_H": Xi.Camera.Mode_2_12_HDR_H,
    "4_12_CMS_HDR_HL": Xi.Camera.Mode_4_12_CMS_HDR_HL,
    "2_14_HDR_L": Xi.Camera.Mode_2_14_HDR_L,
    "2_14_HDR_H": Xi.Camera.Mode_2_14_HDR_H,
    "2_12_CMS_A_L": Xi.Camera.Mode_2_12_CMS_A_L,
    "2_12_CMS_A_H": Xi.Camera.Mode_2_12_CMS_A_H
}

_GpiSelector = {
    "PORT_1": Xi.Camera.GPISelector_Port_1,
    "PORT_2": Xi.Camera.GPISelector_Port_2,
    "PORT_3": Xi.Camera.GPISelector_Port_3,
    "PORT_4": Xi.Camera.GPISelector_Port_4,
    "PORT_5": Xi.Camera.GPISelector_Port_5,
    "PORT_6": Xi.Camera.GPISelector_Port_6,
    "PORT_7": Xi.Camera.GPISelector_Port_7,
    "PORT_8": Xi.Camera.GPISelector_Port_8,
    "PORT_9": Xi.Camera.GPISelector_Port_9,
    "PORT_10": Xi.Camera.GPISelector_Port_10,
    "PORT_11": Xi.Camera.GPISelector_Port_11,
    "PORT_12": Xi.Camera.GPISelector_Port_12,
}

_GpoSelector = {
    "PORT_1": Xi.Camera.GPOSelector_Port_1,
    "PORT_2": Xi.Camera.GPOSelector_Port_2,
    "PORT_3": Xi.Camera.GPOSelector_Port_3,
    "PORT_4": Xi.Camera.GPOSelector_Port_4,
    "PORT_5": Xi.Camera.GPOSelector_Port_5,
    "PORT_6": Xi.Camera.GPOSelector_Port_6,
    "PORT_7": Xi.Camera.GPOSelector_Port_7,
    "PORT_8": Xi.Camera.GPOSelector_Port_8,
    "PORT_9": Xi.Camera.GPOSelector_Port_9,
    "PORT_10": Xi.Camera.GPOSelector_Port_10,
    "PORT_11": Xi.Camera.GPOSelector_Port_11,
    "PORT_12": Xi.Camera.GPOSelector_Port_12,
}

_GpoMode = {
    "OFF": Xi.Camera.GPOMode_Off,
    "ON": Xi.Camera.GPOMode_On,
    "FRAME_ACTIVE": Xi.Camera.GPOMode_Frame_Active,
    "NEG_FRAME_ACTIVE": Xi.Camera.GPOMode_Neg_Frame_Active,
    "EXPOSURE_ACTIVE": Xi.Camera.GPOMode_Exposure_Active,
    "NEG_EXPOSURE_ACTIVE": Xi.Camera.GPOMode_Neg_Exposure_Active,
    "FRAME_TRIGGER_WAIT": Xi.Camera.GPOMode_Frame_Trigger_Wait,
    "NEG_FRAME_TRIGGER_WAIT": Xi.Camera.GPOMode_Neg_Frame_Trigger_Wait,
    "EXPOSURE_PULSE": Xi.Camera.GPOMode_Exposure_Pulse,
    "NEG_EXPOSURE_PULSE": Xi.Camera.GPOMode_Neg_Exposure_Pulse,
    "BUSY": Xi.Camera.GPOMode_Busy,
    "NEG_BUSY": Xi.Camera.GPOMode_Neg_Busy,
    "HIGH_IMPEDANCE": Xi.Camera.GPOMode_High_Impedance,
    "FRAME_BUFFER_OVERFLOW": Xi.Camera.GPOMode_Frame_Buffer_Overflow,
    "EXPOSURE_ACTIVE_FIRST_ROW": Xi.Camera.GPOMode_Exposure_Active_First_Row,
    "NEG_EXPOSURE_ACTIVE_FIRST_ROW": Xi.Camera.GPOMode_Neg_Exposure_Active_First_Row,
    "EXPOSURE_ACTIVE_ALL_ROWS": Xi.Camera.GPOMode_Exposure_Active_All_Rows,
    "NEG_EXPOSURE_ACTIVE_ALL_ROWS": Xi.Camera.GPOMode_Neg_Exposure_Active_All_Rows,
}


_TempControlMode = {
    "OFF": Xi.Camera.TempControlMode_Off,
    "AUTO": Xi.Camera.TempControlMode_Auto,
    "MANUAL": Xi.Camera.TempControlMode_Manual,
}


_GainSelector = {
    "ALL": Xi.Camera.GainSelector_All,
    "ANALOG_ALL": Xi.Camera.GainSelector_Analog_All,
    "DIGITAL_ALL": Xi.Camera.GainSelector_Digital_All,
    "ANALOG_TAP1": Xi.Camera.GainSelector_Analog_Tap1,
    "ANALOG_TAP2": Xi.Camera.GainSelector_Analog_Tap2,
    "ANALOG_TAP3": Xi.Camera.GainSelector_Analog_Tap3,
    "ANALOG_TAP4": Xi.Camera.GainSelector_Analog_Tap4,
    "ANALOG_NORTH": Xi.Camera.GainSelector_Analog_North,
    "ANALOG_SOUTH": Xi.Camera.GainSelector_Analog_South,
}

_Thermometer = {
    "DIE_RAW": Xi.Camera.Thermometer_Die_Raw,
    "SENSOR_DIE": Xi.Camera.Thermometer_Sensor_Die,
    "SENSOR_BOARD": Xi.Camera.Thermometer_Sensor_Board,
    "INTERFACE_BOARD": Xi.Camera.Thermometer_Interface_Board,
    "FRONT_HOUSING": Xi.Camera.Thermometer_Front_Housing,
    "REAR_HOUSING": Xi.Camera.Thermometer_Rear_Housing,
    "TEC1_COLD": Xi.Camera.Thermometer_TEC1_Cold,
    "TEC1_HOT": Xi.Camera.Thermometer_TEC1_Hot,
}

_ThermalElement = {
    "TEC1": Xi.Camera.ThermalElement_TEC1,
    "TEC2": Xi.Camera.ThermalElement_TEC2,
    "FAN1": Xi.Camera.ThermalElement_Fan1,
    "FAN_START_THRESHOLD": Xi.Camera.ThermalElement_Fan_Start_Threshold,
}

_ExposureSelector = {
    "COMMON": Xi.Camera.ExposureSelector_Common,
    "GROUP1": Xi.Camera.ExposureSelector_Group1,
    "GROUP2": Xi.Camera.ExposureSelector_Group2,
}

_Downsampling = {
    "1X1": Xi.Camera.Downsampling_1x1,
    "2X2": Xi.Camera.Downsampling_2x2,
    "3X3": Xi.Camera.Downsampling_3x3,
    "4X4": Xi.Camera.Downsampling_4x4,
    "5X5": Xi.Camera.Downsampling_5x5,
    "6X6": Xi.Camera.Downsampling_6x6,
    "7X7": Xi.Camera.Downsampling_7x7,
    "8X8": Xi.Camera.Downsampling_8x8,
    "9X9": Xi.Camera.Downsampling_9x9,
    "10X10": Xi.Camera.Downsampling_10x10,
    "16X16": Xi.Camera.Downsampling_16x16,
}

_DownsamplingType = {
    "BINNING": Xi.Camera.DownsamplingType_Binning,
    "SKIPPING": Xi.Camera.DownsamplingType_Skipping,
}

_TestPatternGenerator = {
    "SENSOR": Xi.Camera.TestPatternGenerator_Sensor,
    "FPGA": Xi.Camera.TestPatternGenerator_FPGA,
}

_TestPattern = {
    "OFF": Xi.Camera.TestPattern_Off,
    "BLACK": Xi.Camera.TestPattern_Black,
    "WHITE": Xi.Camera.TestPattern_White,
    "GREY_HORIZONTAL": Xi.Camera.TestPattern_Grey_Horizontal,
    "GREY_VERTICAL": Xi.Camera.TestPattern_Grey_Vertical,
    "GREY_HORIZONTAL_MOVING": Xi.Camera.TestPattern_Grey_Horizontal_Moving,
    "GREY_VERTICAL_MOVING": Xi.Camera.TestPattern_Grey_Vertical_Moving,
    "LINE_HORIZONTAL_MOVING": Xi.Camera.TestPattern_Line_Horizontal_Moving,
    "LINE_VERTICAL_MOVING": Xi.Camera.TestPattern_Line_Vertical_Moving,
    "COLOR_BAR": Xi.Camera.TestPattern_Color_Bar,
    "FRAME_COUNTER": Xi.Camera.TestPattern_Frame_Counter,
    "COUNTER": Xi.Camera.TestPattern_Counter,
}

_ImageFormat = {
    "MONO8": Xi.Camera.ImageFormat_Mono8,
    "MONO16": Xi.Camera.ImageFormat_Mono16,
    "RGB24": Xi.Camera.ImageFormat_RGB24,
    "RGB32": Xi.Camera.ImageFormat_RGB32,
    "RGB_PLANAR": Xi.Camera.ImageFormat_RGB_Planar,
    "RAW8": Xi.Camera.ImageFormat_Raw8,
    "RAW16": Xi.Camera.ImageFormat_Raw16,
    "TRANSPORT": Xi.Camera.ImageFormat_Transport,
    "RGB48": Xi.Camera.ImageFormat_RGB48,
    "RGB64": Xi.Camera.ImageFormat_RGB64,
    "RGB16_PLANAR": Xi.Camera.ImageFormat_RGB16_Planar,
    "RAW8X2": Xi.Camera.ImageFormat_Raw8x2,
    "RAW8X4": Xi.Camera.ImageFormat_Raw8x4,
    "RAW16X2": Xi.Camera.ImageFormat_Raw16x2,
    "RAW16X4": Xi.Camera.ImageFormat_Raw16x4,
    "RAW32": Xi.Camera.ImageFormat_Raw32,
    "RAW32_FLOAT": Xi.Camera.ImageFormat_Raw32_Float,
}

_Shutter = {
    "GLOBAL": Xi.Camera.Shutter_Global,
    "ROLLING": Xi.Camera.Shutter_Rolling,
    "RESET_RELEASE": Xi.Camera.Shutter_Reset_Release,
}

_Taps = {
    "1": Xi.Camera.Taps_1,
    "2": Xi.Camera.Taps_2,
    "4": Xi.Camera.Taps_4,
}

_InterlineExpMode = {
    "OFF": Xi.Camera.InterlineExpMode_Off,
    "ON": Xi.Camera.InterlineExpMode_On,
}

_BinningEngine = {
    "SENSOR": Xi.Camera.BinningEngine_Sensor,
    "FPGA": Xi.Camera.BinningEngine_FPGA,
    "HOST": Xi.Camera.BinningEngine_Host,
}

_BinningPattern = {
    "MONO": Xi.Camera.BinningPattern_Mono,
    "BAYER": Xi.Camera.BinningPattern_Bayer,
}

_DecimationEngine = {
    "SENSOR": Xi.Camera.DecimationEngine_Sensor,
    "FPGA": Xi.Camera.DecimationEngine_FPGA,
    "HOST": Xi.Camera.DecimationEngine_Host,
}

_DecimationPattern = {
    "MONO": Xi.Camera.DecimationPattern_Mono,
    "BAYER": Xi.Camera.DecimationPattern_Bayer,
}

_CounterSelector = {
    "SKIPPED_FRAMES_TRANSPORT": Xi.Camera.CounterSelector_Skipped_Frames_Transport,
    "SKIPPED_FRAMES_API": Xi.Camera.CounterSelector_Skipped_Frames_API,
    "MISSED_TRIGGER_OVERLAP": Xi.Camera.CounterSelector_Missed_Trigger_Overlap,
    "MISSED_TRIGGER_BUFFER_FULL": Xi.Camera.CounterSelector_Missed_Trigger_Buffer_Full,
    "FRAME_BUFFER_FULL": Xi.Camera.CounterSelector_Frame_Buffer_Full,
}

_AcqTimingMode = {
    "FREE_RUN": Xi.Camera.AcqTimingMode_Free_Run,
    "FRAME_RATE": Xi.Camera.AcqTimingMode_Frame_Rate,
    "FRAME_RATE_LIMIT": Xi.Camera.AcqTimingMode_Frame_Rate_Limit,
}

_FeatureSelector = {
    "ZERO_ROT_ENABLE": Xi.Camera.FeatureSelector_Zero_ROT_Enable,
    "BLACK_LEVEL_CLAMP": Xi.Camera.FeatureSelector_Black_Level_Clamp,
    "FPGA_DIGITAL_GAIN_DISABLE": Xi.Camera.FeatureSelector_FPGA_Digital_Gain_Disable,
    "ACQUISITION_RUNNING": Xi.Camera.FeatureSelector_Acquisition_Running,
    "TIMING_MODE": Xi.Camera.FeatureSelector_Timing_Mode,
    "PARALLEL_ADC": Xi.Camera.FeatureSelector_Parallel_ADC,
    "BLACK_LEVEL_OFFSET_RAW": Xi.Camera.FeatureSelector_Black_Level_Offset_Raw,
}

_TriggerPolarity = {
    "LOW_FALLING": Xi.Camera.TriggerPolarity_Low_Falling,
    "HIGH_RISING": Xi.Camera.TriggerPolarity_High_Rising
}

_GpiMode = {
    "OFF": Xi.Camera.GPIMode_Off,
    "TRIGGER": Xi.Camera.GPIMode_Trigger,
    "EXT_EVENT": Xi.Camera.GPIMode_Ext_Event,
}

_LedSelector = {
    "LED_1": Xi.Camera.LEDSelector_1,
    "LED_2": Xi.Camera.LEDSelector_2,
    "LED_3": Xi.Camera.LEDSelector_3,
    "LED_4": Xi.Camera.LEDSelector_4,
    "LED_5": Xi.Camera.LEDSelector_5,
}

_LedMode = {
    "HEARTBEAT": Xi.Camera.LEDMode_Heartbeat,
    "TRIGGER_ACTIVE": Xi.Camera.LEDMode_Trigger_Active,
    "EXT_EVENT_ACTIVE": Xi.Camera.LEDMode_Ext_Event_Active,
    "LINK": Xi.Camera.LEDMode_Link,
    "ACQUISITION": Xi.Camera.LEDMode_Acquisition,
    "EXPOSURE_ACTIVE": Xi.Camera.LEDMode_Exposure_Active,
    "FRAME_ACTIVE": Xi.Camera.LEDMode_Frame_Active,
    "OFF": Xi.Camera.LEDMode_Off,
    "ON": Xi.Camera.LEDMode_On,
    "BLINK": Xi.Camera.LEDMode_Blink,
}


READ = AttrWriteType.READ


def _attr(name, dtype, access=AttrWriteType.READ_WRITE, unit="N/A", doc="", enum=None, memorized=False):
    # dispatch to _XimeaCam getX/setX by naming convention
    fget, fset = AttrHelper.make_fget_fset(name, lambda self: _XimeaCam, enum=enum)
    kw = dict(name=name, dtype=dtype, access=access, unit=unit, doc=doc, fget=fget)
    if access == AttrWriteType.READ_WRITE:
        kw["fset"] = fset
    if memorized:
        kw.update(memorized=True, hw_memorized=True)
    return attribute(**kw)


class Ximea(Device):
    core.DEB_CLASS(core.DebModule.DebModApplication, "LimaCCDs")

    # enum dicts used by getAttrStringValueList (name-mangled lookup)
    __Mode = _Mode
    __GainSelector = _GainSelector
    __TempControlMode = _TempControlMode
    __Thermometer = _Thermometer
    __ThermalElement = _ThermalElement
    __ExposureSelector = _ExposureSelector
    __Downsampling = _Downsampling
    __DownsamplingType = _DownsamplingType
    __TestPatternGenerator = _TestPatternGenerator
    __TestPattern = _TestPattern
    __ImageFormat = _ImageFormat
    __Shutter = _Shutter
    __Taps = _Taps
    __InterlineExpMode = _InterlineExpMode
    __BinningEngine = _BinningEngine
    __BinningPattern = _BinningPattern
    __DecimationEngine = _DecimationEngine
    __DecimationPattern = _DecimationPattern
    __CounterSelector = _CounterSelector
    __AcqTimingMode = _AcqTimingMode
    __FeatureSelector = _FeatureSelector
    __TriggerPolarity = _TriggerPolarity
    __GpiSelector = _GpiSelector
    __GpiMode = _GpiMode
    __GpoSelector = _GpoSelector
    __GpoMode = _GpoMode
    __LedSelector = _LedSelector
    __LedMode = _LedMode
    __HorizontalBinningPattern = _BinningPattern
    __VerticalBinningPattern = _BinningPattern
    __HorizontalDecimationPattern = _DecimationPattern
    __VerticalDecimationPattern = _DecimationPattern

    # ------------------------------------------------------------------
    #    Device properties (consumed by get_control)
    # ------------------------------------------------------------------
    camera_id = device_property(dtype=str)
    trigger_gpi_port = device_property(dtype=str, default_value="PORT_2")
    readout_time = device_property(dtype=float, default_value=0.0)
    gpo_port = device_property(dtype=str, default_value="PORT_3")
    gpo_mode = device_property(dtype=str, default_value="FRAME_ACTIVE")
    timeout = device_property(dtype=int, default_value=200)
    startup_temp_control_mode = device_property(dtype=str, default_value="AUTO")
    startup_target_temp = device_property(dtype=float, default_value=25.0)
    startup_mode = device_property(dtype=str, default_value="2_12_HDR_HL")

    @core.DEB_MEMBER_FUNCT
    def init_device(self):
        Device.init_device(self)
        self.set_state(DevState.ON)

    @command(dtype_in=str, dtype_out=(str,))
    @core.DEB_MEMBER_FUNCT
    def getAttrStringValueList(self, attr_name):
        return AttrHelper.get_attr_string_value_list(self, attr_name)

    # ------------------------------------------------------------------
    #    Attributes, dispatched to the camera by naming convention
    # ------------------------------------------------------------------
    trigger_polarity = _attr('trigger_polarity', DevString, doc='Select trigger polarity', enum=_TriggerPolarity)
    software_trigger = _attr('software_trigger', DevBoolean, doc='Software trigger; write to generate trigger, reads always false')
    gpi_selector = _attr('gpi_selector', DevString, doc='Select GPI to configure', enum=_GpiSelector)
    gpi_mode = _attr('gpi_mode', DevString, doc='Select GPI mode', enum=_GpiMode)
    gpi_level = _attr('gpi_level', DevLong, READ, doc='Read GPI level')
    gpi_level_at_exp_start = _attr('gpi_level_at_exp_start', DevLong, READ, doc='Read GPI level at exposure start')
    gpi_level_at_exp_end = _attr('gpi_level_at_exp_end', DevLong, READ, doc='Read GPI level at exposure end')
    gpi_debounce = _attr('gpi_debounce', DevBoolean, doc='Enable GPI debounce')
    gpo_selector = _attr('gpo_selector', DevString, doc='Select GPO to configure', enum=_GpoSelector)
    gpo_mode = _attr('gpo_mode', DevString, doc='Select GPO mode', enum=_GpoMode)
    led_selector = _attr('led_selector', DevString, doc='Select LED to configure', enum=_LedSelector)
    led_mode = _attr('led_mode', DevString, doc='Select LED mode', enum=_LedMode)
    mode = _attr('mode', DevString, doc='Select configuration preset', enum=_Mode)
    gain_selector = _attr('gain_selector', DevString, doc='Select gain type', enum=_GainSelector)
    gain = _attr('gain', DevLong, unit='dB', doc='Gain value')
    is_cooled = _attr('is_cooled', DevLong, READ, doc='Is the camera cooled')
    readout_time_attr = _attr('readout_time', DevDouble, doc='camera hw readout time', memorized=True)
    temp_control_mode = _attr('temp_control_mode', DevString, doc='Temperature control mode', enum=_TempControlMode, memorized=True)
    temp_target = _attr('temp_target', DevDouble, unit='*C', doc='Target temperature', memorized=True)
    thermometer = _attr('thermometer', DevString, doc='Select thermometer', enum=_Thermometer)
    temperature = _attr('temperature', DevDouble, READ, unit='*C', doc='Thermometer temperature')
    temp_chip = _attr('temp_chip', DevDouble, READ, unit='*C', doc='Camera sensor temperature')
    temp_housing = _attr('temp_housing', DevDouble, READ, unit='*C', doc='Camera housing temperature')
    temp_back = _attr('temp_back', DevDouble, READ, unit='*C', doc='Camera housing back side temperature')
    temp_sensor = _attr('temp_sensor', DevDouble, READ, unit='*C', doc='Sensor board temperature')
    thermal_element = _attr('thermal_element', DevString, doc='Thermal control element', enum=_ThermalElement)
    thermal_element_value = _attr('thermal_element_value', DevDouble, unit='%', doc='Thermal element control value')
    exposure_selector = _attr('exposure_selector', DevString, doc='Exposure mode selector', enum=_ExposureSelector)
    burst_count = _attr('burst_count', DevLong, doc='Burst count')
    downsampling = _attr('downsampling', DevString, doc='Downsampling value', enum=_Downsampling)
    downsampling_type = _attr('downsampling_type', DevString, doc='Downsampling type', enum=_DownsamplingType)
    test_pattern_generator = _attr('test_pattern_generator', DevString, doc='Test pattern generator', enum=_TestPatternGenerator)
    test_pattern = _attr('test_pattern', DevString, doc='Test pattern', enum=_TestPattern)
    image_format = _attr('image_format', DevString, doc='Image format', enum=_ImageFormat)
    shutter = _attr('shutter', DevString, doc='Shutter mode', enum=_Shutter)
    taps = _attr('taps', DevString, doc='Sensor taps', enum=_Taps)
    auto_exposure_gain = _attr('auto_exposure_gain', DevBoolean, doc='Auto exposure and gain control')
    auto_white_balance = _attr('auto_white_balance', DevBoolean, doc='Auto white balance control')
    horizontal_flip = _attr('horizontal_flip', DevBoolean, doc='Horizontal flip')
    vertical_flip = _attr('vertical_flip', DevBoolean, doc='Vertical flip')
    interline_exp_mode = _attr('interline_exp_mode', DevString, doc='Interline exposure mode', enum=_InterlineExpMode)
    binning_engine = _attr('binning_engine', DevString, doc='Binning engine selector', enum=_BinningEngine)
    horizontal_binning_pattern = _attr('horizontal_binning_pattern', DevString, doc='Binning horizontal pattern', enum=_BinningPattern)
    vertical_binning_pattern = _attr('vertical_binning_pattern', DevString, doc='Binning vertical pattern', enum=_BinningPattern)
    decimation_engine = _attr('decimation_engine', DevString, doc='Decimation engine selector', enum=_DecimationEngine)
    horizontal_decimation = _attr('horizontal_decimation', DevLong, doc='Horizontal decimation value')
    vertical_decimation = _attr('vertical_decimation', DevLong, doc='Vertical decimation value')
    horizontal_decimation_pattern = _attr('horizontal_decimation_pattern', DevString, doc='Decimation horizontal pattern', enum=_DecimationPattern)
    vertical_decimation_pattern = _attr('vertical_decimation_pattern', DevString, doc='Decimation vertical pattern', enum=_DecimationPattern)
    exposure_priority = _attr('exposure_priority', DevDouble, doc='Exposure priority (0.8 - exposure 80%, gain 20%)')
    auto_gain_limit = _attr('auto_gain_limit', DevLong, doc='Gain limit for AEAG procedure')
    auto_exposure_limit = _attr('auto_exposure_limit', DevLong, unit='us', doc='Exposure limit for AEAG procedure')
    auto_intensity_level = _attr('auto_intensity_level', DevDouble, unit='%', doc='Target average intensity for AEAG procedure')
    bandwidth_limit = _attr('bandwidth_limit', DevDouble, unit='Mb/s', doc='Bandwidth limit')
    bandwidth_limit_enabled = _attr('bandwidth_limit_enabled', DevBoolean, doc='Enable bandwidth limiting')
    available_bandwidth = _attr('available_bandwidth', DevDouble, READ, unit='Mb/s', doc='Measured available bandwidth')
    frame_rate = _attr('frame_rate', DevDouble, unit='Hz', doc='Frame rate (or limit)')
    counter_selector = _attr('counter_selector', DevString, doc='Counter selector', enum=_CounterSelector)
    counter_value = _attr('counter_value', DevLong, READ, doc='Selected counter value')
    acq_timing_mode = _attr('acq_timing_mode', DevString, doc='Acquisition timing mode', enum=_AcqTimingMode)
    trigger_delay = _attr('trigger_delay', DevLong, unit='us', doc='Trigger delay')
    acq_status = _attr('acq_status', DevBoolean, READ, doc='Acquisition status')
    feature_selector = _attr('feature_selector', DevString, doc='Sensor additional features', enum=_FeatureSelector)
    feature_value = _attr('feature_value', DevLong, doc='Selected feature value')
    plugin_version = _attr('plugin_version', DevString, READ, doc='Ximea plugin version number')
    timeout_attr = _attr('timeout', DevLong, unit='ms', doc='Timeout for internal loop (on top of exposure time)', memorized=True)
    camera_serial_number = _attr('camera_serial_number', DevString, READ, doc='Camera serial number')


# ----------------------------------------------------------------------------
# Plugins
# ----------------------------------------------------------------------------
_XimeaCam = None
_XimeaInterface = None


def get_control(
    camera_id,
    trigger_gpi_port="PORT_2",
    gpo_port="PORT_2",
    gpo_mode="FRAME_ACTIVE",
    timeout=200,
    startup_temp_control_mode="AUTO",
    startup_target_temp=25.0,
    startup_mode="2_12_HDR_HL",
    **keys
):
    global _XimeaCam
    global _XimeaInterface

    # properties are passed as strings by LimaCCDs, convert them
    if _XimeaCam is None:
        _XimeaCam = Xi.Camera(
            int(camera_id),
            _GpiSelector[trigger_gpi_port.upper()],
            _GpoSelector[gpo_port.upper()],
            _GpoMode[gpo_mode.upper()],
            int(timeout),
            _TempControlMode[startup_temp_control_mode.upper()],
            float(startup_target_temp),
            _Mode[startup_mode.upper()],
        )
        _XimeaInterface = Xi.Interface(_XimeaCam)
    return core.CtControl(_XimeaInterface)


def get_tango_specific_class_n_device():
    return Ximea.TangoClassClass, Ximea
