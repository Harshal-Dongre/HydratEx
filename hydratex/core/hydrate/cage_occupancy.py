from hydratex.config.system_conditions import SystemConditions, EquilibriumConditions
from hydratex.config.system_config import SystemConfig
from hydratex.core.hydrate.hydrate_structure import (
    HydratePureOccupancy,
    OccupancyData,
)
from hydratex.core.hydrate.langmuir_constant import langmuir_constant_cache
from hydratex.core.vapor.equation_of_state import EoSResults
from hydratex.data.create_guest_bundle import GuestBundle
from hydratex.utils.unwrap_dict_dataclass import unwrap_single


class CageOccupancy:

    def __init__(self,
                 sys_config: SystemConfig,
                 eos_result_dict: dict[str, EoSResults],
                 sys_operate_cond: SystemConditions | EquilibriumConditions,
                 guest_bundle_dict: dict[str, GuestBundle]
                 ):
        self.sys_config = sys_config
        self.eos_result_dict = eos_result_dict
        self.sys_operate_cond = sys_operate_cond
        self.guest_bundle_dict = guest_bundle_dict

    def evaluate(self):
        if self.sys_operate_cond.temperature is None:
            raise ValueError("Temperature cannot be 'None' for Cage Occupancy compute.")

        langmuir_constants = langmuir_constant_cache(
            temperature=self.sys_operate_cond.temperature,
            sys_config=self.sys_config,
            guest_bundle_dict=self.guest_bundle_dict,
        )

        small_lang = langmuir_constants["small"]  # small_cage_langmuir_const
        large_lang = langmuir_constants["large"]  # large_cage_langmuir_const

        eos_result = unwrap_single(self.eos_result_dict, label="pure system EOS results")
        vapor_fugacity = eos_result.fugacity_vapor

        occupancy_small = small_lang * vapor_fugacity / (1 + small_lang * vapor_fugacity)
        occupancy_large = large_lang * vapor_fugacity / (1 + large_lang * vapor_fugacity)

        crystal_occupancy = HydratePureOccupancy(
            structure=self.sys_config.hyd_structure,
            guest=self.sys_config.primary_guest,
            small=OccupancyData(LangmuirConst=small_lang, FractionalOcc=occupancy_small),
            large=OccupancyData(LangmuirConst=large_lang, FractionalOcc=occupancy_large),
        )

        return crystal_occupancy
