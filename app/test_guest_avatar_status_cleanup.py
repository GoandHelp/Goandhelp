import ast
import inspect
import unittest

import reflex as rx

from app.avatars import USER_AVATAR
from app.components import bottom_nav, guest_filters, guest_map
from app.components.map_loading import map_loading_logo


class GuestAvatarStatusCleanupTests(unittest.TestCase):
    def test_profile_button_uses_shared_silhouette_and_preserves_member_actions(
        self,
    ):
        component = bottom_nav.profile_button()
        self.assertIsInstance(component, rx.Component)
        self.assertTrue(component.render())

        source = inspect.getsource(bottom_nav.profile_button)
        tree = ast.parse(source)
        image_calls = [
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "image"
        ]
        shared_avatar_call = next(
            (
                node
                for node in image_calls
                if any(
                    keyword.arg == "src"
                    and isinstance(keyword.value, ast.Name)
                    and keyword.value.id == "USER_AVATAR"
                    for keyword in node.keywords
                )
            ),
            None,
        )
        self.assertIsNotNone(shared_avatar_call)
        shared_avatar_source = ast.unparse(shared_avatar_call)
        alt_keyword = next(
            keyword
            for keyword in shared_avatar_call.keywords
            if keyword.arg == "alt"
        )
        self.assertIsInstance(alt_keyword.value, ast.Call)
        self.assertIsInstance(alt_keyword.value.func, ast.Name)
        self.assertEqual(alt_keyword.value.func.id, "ui")
        self.assertIsInstance(alt_keyword.value.args[0], ast.Constant)
        self.assertEqual(alt_keyword.value.args[0].value, "Your profile photo")
        self.assertIn("size-[36px]", shared_avatar_source)
        self.assertIn("rounded-full", shared_avatar_source)
        self.assertIn("animal_avatar(ProfileState.avatar_seed)", source)
        self.assertIn("ProfileState.avatar_path", source)
        self.assertIn('ProfileState.active_tab == "profile"', source)
        self.assertIn("activity_dot(NotificationState.reviews_unread)", source)
        self.assertIn("_click_handler(", source)
        self.assertIn(
            'ProfileState.navigate_from_bottom_nav("profile", "")', source
        )
        self.assertIn("disabled=loading", source)
        self.assertIn('ui("Profile")', source)

    def test_guest_map_has_no_collapsed_status_overlay_and_keeps_drawer_status(
        self,
    ):
        component = guest_map.guest_map_canvas()
        self.assertIsInstance(component, rx.Component)
        self.assertTrue(component.render())

        canvas_source = inspect.getsource(guest_map.guest_map_canvas)
        self.assertNotIn("guest_filter_status", canvas_source)
        self.assertNotIn("absolute top-24 left-3", canvas_source)
        self.assertIn("guest_filter_drawer()", canvas_source)
        self.assertIn("rx.fragment()", canvas_source)
        self.assertIn(
            "brand_mark()", inspect.getsource(guest_map.guest_map_brand_lockup)
        )
        self.assertIn("map_loading_logo()", canvas_source)

        drawer_source = inspect.getsource(guest_filters.guest_filter_drawer)
        self.assertIn("guest_filter_status()", drawer_source)
        self.assertIn("guest_categories()", drawer_source)
        self.assertIn("guest_rewards()", drawer_source)
        self.assertIn("guest_location_row()", drawer_source)
        self.assertIn("guest_distance_block()", drawer_source)
        self.assertIn("GuestMapState.clear_filters", drawer_source)
        self.assertIn("GuestMapState.submit_search", drawer_source)

        loading_component = map_loading_logo()
        self.assertIsInstance(loading_component, rx.Component)
        self.assertTrue(loading_component.render())
        loading_source = inspect.getsource(map_loading_logo)
        self.assertIn('role="status"', loading_source)
        self.assertIn('class_name="sr-only"', loading_source)
        self.assertEqual(bottom_nav.USER_AVATAR, USER_AVATAR)


if __name__ == "__main__":
    unittest.main()
