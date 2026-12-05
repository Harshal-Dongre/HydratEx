import numpy as np
from scipy.constants import Boltzmann, pi

from hydratex.config.system_config import SystemConfig
from hydratex.core.exceptions import UnsupportedModelError
from hydratex.core.hydrate.spherical_cell_potential import (
    compute_del_n_grid,
    safe_cell_potential,
)
from hydratex.data.create_guest_bundle import GuestBundle
from hydratex.utils.unwrap_dict_dataclass import unwrap_single


class LangmuirCache:
    def __init__(self):

        self._cached_temp: float | None = None
        self._cached_langmuir_const: dict[str, float] | None = None

    @staticmethod
    def _compute_langmuir_constant(
            temperature: float,
            sys_config: SystemConfig,
            guest_bundle_dict: dict[str, GuestBundle]
    ):

        bundle = unwrap_single(guest_bundle_dict, label="pure system bundle")

        core = bundle.kihara_parameters.core
        sigma = bundle.kihara_parameters.sigma
        epsilon = bundle.kihara_parameters.epsilon

        if not sys_config.is_pure_system:
            raise UnsupportedModelError(
                "Multiple guests are currently unsupported by HydratEx. Stay tuned."
            )

        crystal_data = bundle.hydrate_lattice
        langmuir_const = {}

        for cage_name, cage in (
                ("small", crystal_data.small),
                ("large", crystal_data.large),
        ):
            radius = cage.radius  # cavity radius
            coordination = cage.coordination  # cavity coordination

            r_range = np.arange(0.0001e-18, radius - core, 0.5e-13)

            del_nr_grid = compute_del_n_grid(
                r_values=r_range, guest_core=core, cavity_radius=radius
            )

            integral = safe_cell_potential(
                r_values=r_range,
                guest_core=core,
                guest_sigma=sigma,
                guest_epsilon=epsilon,
                cavity_radius=radius,
                cavity_coordination=coordination,
                temperature=temperature,
                del_n_r_grid=del_nr_grid,
            )

            langmuir_const[cage_name] = 4 * pi * integral / (Boltzmann * temperature) * 1e6

        return langmuir_const

    def __call__(
            self,
            temperature: float,
            sys_config: SystemConfig,
            guest_bundle_dict: dict[str, GuestBundle],
    ) -> dict[str, float]:

        ENABLE_LANGMUIR_CACHE = True  # False: step validation and True: boost execution speed

        if ENABLE_LANGMUIR_CACHE:
            if (self._cached_temp != temperature
                    or self._cached_langmuir_const is None):
                langmuir_constant = self._compute_langmuir_constant(
                    temperature=temperature,
                    sys_config=sys_config,
                    guest_bundle_dict=guest_bundle_dict)

                self._cached_langmuir_const = langmuir_constant
                self._cached_temp = temperature

            return self._cached_langmuir_const

        else:
            langmuir_constant = self._compute_langmuir_constant(
                temperature=temperature,
                sys_config=sys_config,
                guest_bundle_dict=guest_bundle_dict)

            return langmuir_constant

    def clear(self):
        self._cached_temp = None
        self._cached_langmuir_const = None


# initialize empty state
langmuir_constant_cache = LangmuirCache()
